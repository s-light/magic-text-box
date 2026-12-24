#!/bin/sh
# Run on the laptop: switch the paper printing on the board off or on again.
# The file is NO_PRINT in game/hardware/printer.py; a reboot removes it.
set -eu

case "${1:-}" in
off) ssh magic-text-box "touch /tmp/mtb-no-print" ;;
on) ssh magic-text-box "rm -f /tmp/mtb-no-print" ;;
*)
    echo "usage: $0 on|off" >&2
    exit 1
    ;;
esac
echo "printing $1"
