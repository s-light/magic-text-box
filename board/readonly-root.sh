#!/bin/sh
# Run once on the board, with sudo, after install.sh: lock the SD card, so that
# pulling the power cannot damage the system. Takes effect at the next boot.
# The progress stick stays writable.
#
# / gets 'ro' in /etc/fstab, as in the sibling projects light-desk and
# haptic_audio_player. To undo by hand: copy /etc/fstab.bak-before-ro back (if
# the board does not come up: with the SD card in another computer).
set -eu

if [ "$(id -u)" -ne 0 ]; then
    echo "run with sudo" >&2
    exit 1
fi
# run again on a locked card: unlock it for this run
if findmnt -no OPTIONS / | grep -qE '(^|,)ro(,|$)'; then
    mount -o remount,rw /
    trap 'sync; mount -o remount,ro /' EXIT
fi

# readwrite.sh and readonly.sh without a password, for deploy.sh: exactly these
# two commands, checked before they are put in place
rule=$(mktemp)
cat >"$rule" <<'RULE'
mtb ALL=(root) NOPASSWD: /usr/bin/mount -o remount\,rw /, /usr/bin/mount -o remount\,ro /
RULE
visudo -cqf "$rule"
install -m 440 "$rule" /etc/sudoers.d/magic-text-box-lock
rm "$rule"

# logs stay in RAM
mkdir -p /etc/systemd/journald.conf.d
printf '[Journal]\nStorage=volatile\n' >/etc/systemd/journald.conf.d/volatile.conf

# Armbian's RAM log copies itself back to the card; a plain tmpfs replaces it
if [ -e /etc/default/armbian-ramlog ]; then
    sed -i 's/^ENABLED=.*/ENABLED=false/' /etc/default/armbian-ramlog
fi

# these only write to the card (not stopped now, only from the next boot on)
for unit in armbian-ramlog.service apt-daily.timer apt-daily-upgrade.timer \
    man-db.timer dpkg-db-backup.timer fstrim.timer e2scrub_all.timer \
    fake-hwclock-save.timer; do
    if systemctl cat "$unit" >/dev/null 2>&1; then
        systemctl disable "$unit"
    fi
done
systemctl mask fake-hwclock-save.timer

[ -e /etc/fstab.bak-before-ro ] || cp /etc/fstab /etc/fstab.bak-before-ro
awk '
    $1 !~ /^#/ && $2 == "/" && $4 !~ /(^|,)ro(,|$)/ { $4 = $4 ",ro" }
    { print }
    $2 == "/var/log" { log_there = 1 }
    $2 == "/var/tmp" { tmp_there = 1 }
    END {
        if (!log_there)
            print "tmpfs /var/log tmpfs defaults,noatime,nosuid,nodev,mode=0755,size=32m 0 0"
        if (!tmp_there)
            print "tmpfs /var/tmp tmpfs defaults,noatime,nosuid,nodev,mode=1777,size=16m 0 0"
    }
' /etc/fstab >/etc/fstab.new
mv /etc/fstab.new /etc/fstab
sync
cat /etc/fstab
echo "done. Reboot to lock the card: sudo reboot"
