"""Terminal version: the slips and the lamps are shown as text.

If MTB_COPY_TO names a device (the board's serial port), everything is shown
there too. If MTB_PROGRESS names a file, progress is saved in it.
Sounds are played with aplay, on the device named in MTB_AUDIO if set.
"""

import os
import select
import subprocess
import sys
from pathlib import Path

import storage
import style
from game import LAMPS, Game

IDLE_SECONDS = 10 * 60  # then the station forgets the visitor

lamps = {n: False for n in LAMPS}
lamps_touched = False


def copy(text):
    path = os.environ.get("MTB_COPY_TO")
    if not path:
        return
    # opened each time: a login on the serial port cuts off open handles
    try:
        fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_NOCTTY | os.O_NONBLOCK)
        try:
            os.write(fd, f"{text}\n".encode())
        finally:
            os.close(fd)
    except OSError:
        pass  # the game must go on without it


def show(text):
    print(text)
    copy(text)


def say(text):
    show(f"\n{style.ansi(text)}\n")


def led(n, on):
    global lamps_touched
    lamps[n] = on
    lamps_touched = True


def show_lamps():
    show("   ".join(f"({'*' if on else ' '}) {n}" for n, on in lamps.items()))


def sound(name):
    """Play sounds/<name>.wav without waiting for it to end."""
    device = os.environ.get("MTB_AUDIO")
    command = ["aplay", "-q"] + (["-D", device] if device else [])
    try:
        subprocess.Popen(
            command + [Path(__file__).parent / "sounds" / f"{name}.wav"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except OSError:
        pass  # no aplay: the game is silent


def read_line(timeout):
    """One line of input, or None if nothing came within the timeout."""
    print("> ", end="", flush=True)
    if not select.select([sys.stdin], [], [], timeout)[0]:
        return None
    line = sys.stdin.readline()
    if not line:
        raise EOFError
    return line.rstrip("\n")


def main():
    global lamps_touched
    path = os.environ.get("MTB_PROGRESS")
    if path:
        save = lambda progress: storage.save(path, progress)
        game = Game(say, led, storage.load(path), save, sound)
    else:
        game = Game(say, led, sound=sound)
    game.start()
    try:
        while True:
            # only a station that was used has something to forget
            line = read_line(IDLE_SECONDS if game.used else None)
            if line is None:
                game.reset()
                lamps_touched = False
                continue
            copy(f"> {line}")
            game.handle(line)
            if lamps_touched:
                show_lamps()
                lamps_touched = False
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
