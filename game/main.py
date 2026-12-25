"""The game in a terminal: the slips and the lamps are shown as text.

The slips are also printed, as hardware/printer.py describes.
If MTB_COPY_TO names a device (the board's serial port), everything is shown
there too. If MTB_PROGRESS names a file, progress is saved in it, once its folder can be
written: the game does not wait for the USB stick.
Sounds are played as hardware/sound.py describes.
If MTB_RFID names an I2C bus number, the PN532 reader on it is used.
If MTB_KNOB is set, the rotary knob on the GPIO pins is used.
For testing without the hardware, MTB_SIM lets typed lines stand in for it:
":+5" and ":-3" turn the knob, ":push" pushes it, ":6CECA204" is a tag.
MTB_CHAPTER names the chapter every visitor starts in, to try it out.
If MTB_LEDS names an SPI device, the lamps are lit on the APA102 LEDs there.
"""

import os
import select
import signal
import subprocess
import sys
import time

import storage
import style
from game import LAMPS, Game
from hardware import knob, lights, printer, rfid, sound

IDLE_SECONDS = 10 * 60  # then the station forgets the visitor

lamps = {n: False for n in LAMPS}
lamps_touched = False
strip = None  # the real LEDs, if there are any
POLL_SECONDS = 1  # how often to look for the stick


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


page = []  # what the game has said since the last slip


def say(text):
    show(f"\n{style.ansi(text)}\n")
    page.append(text)


def print_page():
    """Everything one input led to goes on one slip: fed into view once, with
    no gap in between."""
    if page:
        printer.slip(style.printer("\n".join(page)))
        page.clear()


def led(n, on):
    global lamps_touched
    lamps[n] = on
    lamps_touched = True
    if strip:
        strip.lamp(n, on)


def show_lamps():
    show("   ".join(f"({'*' if on else ' '}) {n}" for n, on in lamps.items()))


def effect(name):
    show(f"[lamps: {name}]")
    if strip:
        strip.effect(name)


def status(color):
    show(f"[status: {color}]")
    if strip:
        strip.status(color)


def matrix(frames):
    # left standing in the terminal, to play while the matrix is not built
    for _, cells in frames:
        if cells:
            rows = (
                " ".join("*" if 4 * y + x in cells else "." for x in range(4))
                for y in range(5)
            )
            show("\n".join(rows) + "\n")
    if strip:
        strip.matrix(frames)


def visible(line):
    """Key codes and the like spelled out, to see why a line was refused."""
    return "".join(c if c.isprintable() else repr(c)[1:-1] for c in line)


def numlock_on():
    """The console starts with NumLock off, the number pad then types no digits."""
    if sys.stdin.isatty():
        try:
            subprocess.run(["setleds", "-D", "+num"], stderr=subprocess.DEVNULL)
        except OSError:
            pass  # no setleds: the key is pressed by hand


def wait_for_input(timeout, devices, tick):
    """("line", text) from the keyboard, ("tag", uid) from the RFID reader,
    ("turn", step) or ("push", None) from the knob, or None if nothing came
    within the timeout. devices: the reader and the knob, if there are any.
    tick() is called while waiting."""
    print("> ", end="", flush=True)
    sources = [sys.stdin] + list(devices)
    end = None if timeout is None else time.monotonic() + timeout
    while True:
        ready = select.select(sources, [], [], POLL_SECONDS)[0]
        tick()
        if ready:
            break
        if end is not None and time.monotonic() >= end:
            return None
    for device, event in devices.items():
        if device in ready:
            print()  # leave the prompt line
            return event(device.get())
    line = sys.stdin.readline()
    if not line:
        raise EOFError
    return "line", line.rstrip("\n")


def simulated(line):
    """The hardware event a typed line stands for, see MTB_SIM; else None."""
    if not line.startswith(":") or len(line) < 2:
        return None
    word = line[1:].strip()
    if word == "push":
        return "push", None
    if word[0] in "+-" and word[1:].isdigit():
        return "turn", int(word)
    return "tag", word.upper()


def stop(signum, frame):
    """Shutdown, reboot and restart end the game this way."""
    sys.exit(0)


def main():
    global lamps_touched, strip
    for signum in (signal.SIGTERM, signal.SIGHUP):
        signal.signal(signum, stop)
    numlock_on()
    sound.start()
    printer.start()
    device = os.environ.get("MTB_LEDS")
    if device:
        strip = lights.Lights(device)
        strip.start()
    path = os.environ.get("MTB_PROGRESS")
    if path:
        stick = storage.Stick(path)
        game = Game(
            say,
            led,
            save=stick.save,
            sound=sound.play,
            effect=effect,
            status=status,
            matrix=matrix,
        )
        tick = lambda: stick.poll(game.restore)
    else:
        game = Game(
            say, led, sound=sound.play, effect=effect, status=status, matrix=matrix
        )
        tick = lambda: None
    tick()  # already there: the welcome knows about earlier visitors
    first = os.environ.get("MTB_CHAPTER")
    if first:
        game.skip_to(first)
    bus = os.environ.get("MTB_RFID")
    devices = {}  # each with what its get() means
    if bus:
        devices[rfid.Reader(int(bus))] = lambda uid: ("tag", uid)
    if os.environ.get("MTB_KNOB"):
        devices[knob.Knob()] = lambda event: event
    game.start()
    try:
        while True:
            print_page()
            if strip:
                strip.visitor(game.used)
            # only a station that was used has something to forget
            event = wait_for_input(IDLE_SECONDS if game.used else None, devices, tick)
            if event is None:
                game.reset()
                lamps_touched = False
                continue
            kind, value = event
            if kind == "line" and os.environ.get("MTB_SIM"):
                kind, value = simulated(value) or event
            if kind == "turn":
                # one by one, as the knob sends them
                for _ in range(abs(value)):
                    game.turn(1 if value > 0 else -1)
            elif kind == "push":
                game.push()
            elif kind == "tag":
                copy(f"[tag {value}]")  # to find out the number of a new tag
                game.tag(value)
            else:
                copy(f"> {visible(value)}")
                game.handle(value)
            if lamps_touched:
                show_lamps()
                lamps_touched = False
    except (EOFError, KeyboardInterrupt):
        print()
    finally:
        if strip:
            strip.off()
        print_page()
        printer.stop()


if __name__ == "__main__":
    main()
