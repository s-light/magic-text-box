"""Laptop version: the slips and the lamps are shown in the terminal."""

from game import LAMPS, Game

lamps = {n: False for n in LAMPS}
lamps_touched = False


def say(text):
    print(f"\n{text}\n")


def led(n, on):
    global lamps_touched
    lamps[n] = on
    lamps_touched = True


def show_lamps():
    print("   ".join(f"({'*' if on else ' '}) {n}" for n, on in lamps.items()))


def main():
    global lamps_touched
    game = Game(say, led)
    game.start()
    try:
        while True:
            game.handle(input("> "))
            if lamps_touched:
                show_lamps()
                lamps_touched = False
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
