#!/bin/sh
# Run on the laptop: the station forgets solved puzzles and names.
set -eu

# systemd starts the game again, without the old progress
ssh magic-text-box "rm -f /mnt/mtb-progress/progress.json && pkill -f '[m]agic-text-box/game/main.py' || true"
