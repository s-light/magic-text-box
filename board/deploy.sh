#!/bin/sh
# Run on the laptop: copy the game to the board and restart it.
set -eu
cd "$(dirname "$0")/.."

# a mistake in a text file would stop the game on the board
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover game

# unlock a read-only SD card for the copy
if ssh magic-text-box "findmnt -no OPTIONS / | grep -qE '(^|,)ro(,|\$)'"; then
    trap 'ssh magic-text-box magic-text-box/board/readonly.sh' EXIT
    ssh magic-text-box magic-text-box/board/readwrite.sh
fi

rsync -rtp --exclude=__pycache__ game board magic-text-box:magic-text-box/
# systemd starts the game again; the brackets keep pkill from matching itself
ssh magic-text-box "pkill -f '[m]agic-text-box/game/main.py' || true"
