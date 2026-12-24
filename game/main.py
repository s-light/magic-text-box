"""The game in a terminal: the slips and the lamps are shown as text.

If MTB_PRINTER names the printer's device, the slips are printed there, unless
the file NO_PRINT exists (to save paper while testing).
If MTB_COPY_TO names a device (the board's serial port), everything is shown
there too. If MTB_PROGRESS names a file, progress is saved in it, once its folder can be
written: the game does not wait for the USB stick.
Sounds are played with aplay, on the device named in MTB_AUDIO if set; a
device with CARD=... gets its volume set first.
If MTB_RFID names an I2C bus number, the PN532 reader on it is used.
If MTB_KNOB is set, the rotary knob on the GPIO pins is used.
For testing without the hardware, MTB_SIM lets typed lines stand in for it:
":+5" and ":-3" turn the knob, ":push" pushes it, ":6CECA204" is a tag.
If MTB_LEDS names an SPI device, the lamps are lit on the APA102 LEDs there.
"""

import os
import queue
import select
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

import knob
import lights
import rfid
import storage
import style
from game import LAMPS, Game

IDLE_SECONDS = 10 * 60  # then the station forgets the visitor

lamps = {n: False for n in LAMPS}
lamps_touched = False
strip = None  # the real LEDs, if there are any
POLL_SECONDS = 1  # how often to look for the stick
PRINT_SECONDS = 5  # longest wait for the printer when the game ends
VOLUME = "70%"  # of the sound card
# in /tmp: gone after a reboot, so printing cannot stay off by mistake
NO_PRINT = "/tmp/mtb-no-print"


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


slips = queue.Queue()


def print_slips():
    """Write the slips to the printer, each one completely. A printer that is
    busy or out of paper only holds up this thread, not the game."""
    while True:
        data = slips.get()
        if data is None:
            return
        try:
            # no O_CREAT: without a printer there is nothing to write to
            fd = os.open(os.environ["MTB_PRINTER"], os.O_WRONLY | os.O_APPEND)
            try:
                while data:
                    data = data[os.write(fd, data) :]
            finally:
                os.close(fd)
        except OSError:
            pass  # the game must go on without it


def say(text):
    show(f"\n{style.ansi(text)}\n")
    if os.environ.get("MTB_PRINTER") and not os.path.exists(NO_PRINT):
        slips.put(style.printer(text))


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
    for _, cells in frames:
        if cells:
            show(
                "\n".join(
                    " ".join("*" if 4 * y + x in cells else "." for x in range(4))
                    for y in range(5)
                )
                + "\n"
            )
    if strip:
        strip.matrix(frames)


sounds = queue.Queue()


def sound(name):
    """Play sounds/<name>.wav after the ones before it; the game does not wait."""
    sounds.put(name)


def play_sounds():
    # one at a time: the sound card takes only one player
    while True:
        play(sounds.get())


def play(name):
    device = os.environ.get("MTB_AUDIO")
    command = ["aplay", "-q"] + (["-D", device] if device else [])
    try:
        # here and not at boot: the USB card may turn up after the game
        if device and "CARD=" in device:
            card = device.split("CARD=")[1].split(",")[0]
            subprocess.run(
                ["amixer", "-q", "-c", card, "sset", "PCM", VOLUME],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=2,
            )
        subprocess.run(
            command + [Path(__file__).parent / "sounds" / f"{name}.wav"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except (OSError, subprocess.TimeoutExpired):
        pass  # no aplay or amixer: the game goes on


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
    threading.Thread(target=play_sounds, daemon=True).start()
    printing = threading.Thread(target=print_slips, daemon=True)
    printing.start()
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
            sound=sound,
            effect=effect,
            status=status,
            matrix=matrix,
        )
        tick = lambda: stick.poll(game.restore)
    else:
        game = Game(
            say, led, sound=sound, effect=effect, status=status, matrix=matrix
        )
        tick = lambda: None
    tick()  # already there: the welcome knows about earlier visitors
    bus = os.environ.get("MTB_RFID")
    devices = {}  # each with what its get() means
    if bus:
        devices[rfid.Reader(int(bus))] = lambda uid: ("tag", uid)
    if os.environ.get("MTB_KNOB"):
        devices[knob.Knob()] = lambda event: event
    game.start()
    try:
        while True:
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
                copy(f"> {value}")
                game.handle(value)
            if lamps_touched:
                show_lamps()
                lamps_touched = False
    except (EOFError, KeyboardInterrupt):
        print()
    finally:
        if strip:
            strip.off()
        slips.put(None)
        printing.join(PRINT_SECONDS)  # let the last slip come out


if __name__ == "__main__":
    main()
