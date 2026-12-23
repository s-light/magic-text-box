#!/bin/sh
# Run once on the board, with sudo. Makes the game start at boot.
set -eu
cd "$(dirname "$0")"

# German keyboard layout on the console
sed -i 's/^XKBLAYOUT=.*/XKBLAYOUT="de"/' /etc/default/keyboard
setupcon --save

# USB stick for the game progress; the board also starts without it
stick=/mnt/mtb-progress
mkdir -p "$stick"
grep -q "^LABEL=mtb-progress " /etc/fstab ||
    echo "LABEL=mtb-progress $stick ext4 nofail,noatime,x-systemd.device-timeout=5s 0 2" >>/etc/fstab

# SPI for the LEDs: switch it on and route it to the header (needs a reboot)
env=/boot/armbianEnv.txt
grep -q "^overlays=.*spi-spidev0" "$env" || sed -i 's/^overlays=.*/& spi-spidev0/' "$env"
mkdir -p /boot/overlay-user
dtc -q -@ -I dts -O dtb -o /boot/overlay-user/spi0-pins.dtbo spi0-pins.dts
grep -q "^user_overlays=.*spi0-pins" "$env" ||
    { grep -q "^user_overlays=" "$env" && sed -i 's/^user_overlays=.*/& spi0-pins/' "$env"; } ||
    echo "user_overlays=spi0-pins" >>"$env"

# SPI belongs to root alone; let the spi group write to it
echo 'SUBSYSTEM=="spidev", GROUP="spi", MODE="0660"' >/etc/udev/rules.d/60-spidev.rules
udevadm control --reload
udevadm trigger --subsystem-match=spidev --settle

install -m 644 magic-text-box.service /etc/systemd/system/
systemctl daemon-reload
# a new ext4 file system belongs to root; hand it to the game's user
if [ -e /dev/disk/by-label/mtb-progress ]; then
    mountpoint -q "$stick" || mount "$stick"
    chown mtb:mtb "$stick"
else
    echo "No stick labelled mtb-progress: plug it in and run this script again."
fi
# no login prompt on the first console, and no reboot by Ctrl+Alt+Del
systemctl mask getty@tty1.service ctrl-alt-del.target
systemctl stop getty@tty1.service
systemctl enable magic-text-box.service
systemctl restart magic-text-box.service
systemctl --no-pager status magic-text-box.service
