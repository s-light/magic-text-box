"""The game in a terminal: the slips and the lamps are shown as text.

If MTB_PRINTER names the printer's device, the slips are printed there.
If MTB_COPY_TO names a device (the board's serial port), everything is shown
there too. If MTB_PROGRESS names a file, progress is saved in it.
Sounds are played with aplay, on the device named in MTB_AUDIO if set.
If MTB_RFID names an I2C bus number, the PN532 reader on it is used.
If MTB_LEDS names an SPI device, the lamps are lit on the APA102 LEDs there.
"""

import os
import select
import subprocess
import sys
from pathlib import Path

import apa102
import rfid
import storage
import style
from game import LAMPS, Game

IDLE_SECONDS = 10 * 60  # then the station forgets the visitor

lamps = {n: False for n in LAMPS}
lamps_touched = False
strip = None  # the real LEDs, if there are any


def send(variable, data):
    """Write to the device named in the environment variable, if it is set."""
    path = os.environ.get(variable)
    if not path:
        return
    # opened each time: a login on the serial port cuts off open handles
    try:
        fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_NOCTTY | os.O_NONBLOCK)
        try:
            os.write(fd, data)
        finally:
            os.close(fd)
    except OSError:
        pass  # the game must go on without it


def copy(text):
    send("MTB_COPY_TO", f"{text}\n".encode())


def show(text):
    print(text)
    copy(text)


def say(text):
    show(f"\n{style.ansi(text)}\n")
    send("MTB_PRINTER", style.printer(text))


def led(n, on):
    global lamps_touched
    lamps[n] = on
    lamps_touched = True
    light()


def light():
    if strip:
        strip.show(list(lamps.values()))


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


def wait_for_input(timeout, reader):
    """("line", text) from the keyboard, ("tag", uid) from the RFID reader, or
    None if nothing came within the timeout."""
    print("> ", end="", flush=True)
    sources = [sys.stdin] + ([reader] if reader else [])
    ready = select.select(sources, [], [], timeout)[0]
    if not ready:
        return None
    if reader in ready:
        print()  # leave the prompt line
        return "tag", reader.get()
    line = sys.stdin.readline()
    if not line:
        raise EOFError
    return "line", line.rstrip("\n")


def main():
    global lamps_touched, strip
    device = os.environ.get("MTB_LEDS")
    if device:
        strip = apa102.Strip(device)
        light()  # the LEDs keep their last state over a restart
    path = os.environ.get("MTB_PROGRESS")
    if path:
        save = lambda progress: storage.save(path, progress)
        game = Game(say, led, storage.load(path), save, sound)
    else:
        game = Game(say, led, sound=sound)
    bus = os.environ.get("MTB_RFID")
    reader = rfid.Reader(int(bus)) if bus else None
    game.start()
    try:
        while True:
            # only a station that was used has something to forget
            event = wait_for_input(IDLE_SECONDS if game.used else None, reader)
            if event is None:
                game.reset()
                lamps_touched = False
                continue
            kind, value = event
            if kind == "tag":
                copy(f"[tag {value}]")  # to find out the number of a new tag
                game.tag(value)
            else:
                copy(f"> {value}")
                game.handle(value)
            if lamps_touched:
                show_lamps()
                lamps_touched = False
    except (EOFError, KeyboardInterrupt):
        print()


if __name__ == "__main__":
    main()
