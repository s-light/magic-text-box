#!/bin/sh
# Run once on the board, with sudo. Makes the game start at boot.
set -eu
cd "$(dirname "$0")"

# German keyboard layout on the console
sed -i 's/^XKBLAYOUT=.*/XKBLAYOUT="de"/' /etc/default/keyboard
setupcon --save

install -m 644 magic-text-box.service /etc/systemd/system/
systemctl daemon-reload
# no login prompt on the first console, and no reboot by Ctrl+Alt+Del
systemctl mask getty@tty1.service ctrl-alt-del.target
systemctl stop getty@tty1.service
systemctl enable magic-text-box.service
systemctl restart magic-text-box.service
systemctl --no-pager status magic-text-box.service
