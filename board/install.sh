#!/bin/sh
# Run once on the board, with sudo. Makes the game start at boot.
set -eu
cd "$(dirname "$0")"

if [ "$(id -u)" -ne 0 ]; then
    echo "run with sudo" >&2
    exit 1
fi

if findmnt -no OPTIONS / | grep -qE '(^|,)ro(,|$)'; then
    echo "the SD card is read-only: run board/readwrite.sh first" >&2
    exit 1
fi

# German keyboard layout on the console
sed -i 's/^XKBLAYOUT=.*/XKBLAYOUT="de"/' /etc/default/keyboard
setupcon --save

# USB stick for the game progress; the board also starts without it
stick=/mnt/mtb-progress
mkdir -p "$stick"
# the board can take more than 5 s to see the stick at boot; replace an old line
sed -i '/^LABEL=mtb-progress /d' /etc/fstab
echo "LABEL=mtb-progress $stick ext4 nofail,noatime,x-systemd.device-timeout=30s 0 2" >>/etc/fstab

# I2C for the RFID reader, SPI for the LEDs: switch both on (needs a reboot)
env=/boot/armbianEnv.txt
[ -z "$(tail -c 1 "$env")" ] || echo >>"$env" # end the last line
grep -q "^overlays=" "$env" || echo "overlays=" >>"$env"
for name in i2c2 spi-spidev0; do
    grep -Eq "^overlays=(.* )?$name( |$)" "$env" ||
        sed -i "s/^overlays=.*/& $name/" "$env"
done
sed -i 's/^overlays= */overlays=/' "$env"
# the SPI overlay sets no pins: route it to the header
mkdir -p /boot/overlay-user
dtc -q -@ -I dts -O dtb -o /boot/overlay-user/spi0-pins.dtbo spi0-pins.dts
grep -q "^user_overlays=.*spi0-pins" "$env" ||
    { grep -q "^user_overlays=" "$env" && sed -i 's/^user_overlays=.*/& spi0-pins/' "$env"; } ||
    echo "user_overlays=spi0-pins" >>"$env"

# SPI belongs to root alone; let the spi group write to it
echo 'SUBSYSTEM=="spidev", GROUP="spi", MODE="0660"' >/etc/udev/rules.d/60-spidev.rules
udevadm control --reload
udevadm trigger --subsystem-match=spidev --settle

# the GPIO pins (rotary knob) belong to root alone; let the gpio group use them
echo 'SUBSYSTEM=="gpio", KERNEL=="gpiochip*", GROUP="gpio", MODE="0660"' >/etc/udev/rules.d/60-gpio.rules
udevadm control --reload
udevadm trigger --subsystem-match=gpio --settle

# a fixed name for the receipt printer (USB), writable by the lp group
echo 'SUBSYSTEM=="usbmisc", ATTRS{idVendor}=="05d9", ATTRS{idProduct}=="a795", GROUP="lp", MODE="0660", SYMLINK+="mtb-printer"' \
    >/etc/udev/rules.d/60-mtb-printer.rules
udevadm control --reload
udevadm trigger --subsystem-match=usbmisc --settle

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
