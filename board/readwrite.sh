#!/bin/sh
# On the board: unlock the SD card for changes (see readonly-root.sh).
# Lock it again with readonly.sh, or reboot.
set -eu
sudo -n /usr/bin/mount -o remount,rw /
findmnt -no TARGET,OPTIONS /
