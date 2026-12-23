#!/bin/sh
# On the board: lock the SD card again after readwrite.sh.
set -eu
sync
if ! sudo -n /usr/bin/mount -o remount,ro /; then
    echo "could not lock the card now; reboot to lock it" >&2
    exit 1
fi
findmnt -no TARGET,OPTIONS /
