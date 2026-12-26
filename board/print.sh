#!/bin/sh
# Run on the laptop: switch the paper printing on the board on or off again.
# The file is PRINT in game/hardware/printer.py; a reboot removes it.
set -eu

case "${1:-}" in
on) ssh magic-text-box "touch /tmp/mtb-print" ;;
off) ssh magic-text-box "rm -f /tmp/mtb-print" ;;
*)
    echo "usage: $0 on|off" >&2
    exit 1
    ;;
esac
echo "printing $1"
