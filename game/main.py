"""Terminal version: the slips and the lamps are shown as text.

If MTB_COPY_TO names a device (the board's serial port), everything is shown
there too.
"""

import os

from game import LAMPS, Game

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
    show(f"\n{text}\n")


def led(n, on):
    global lamps_touched
    lamps[n] = on
    lamps_touched = True


def show_lamps():
    show("   ".join(f"({'*' if on else ' '}) {n}" for n, on in lamps.items()))


def main():
    global lamps_touched
    game = Game(say, led)
    game.start()
    try:
        while True:
            line = input("> ")
            copy(f"> {line}")
            game.handle(line)
            if lamps_touched:
                show_lamps()
                lamps_touched = False
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
