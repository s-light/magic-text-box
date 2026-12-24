"""Sounds in the background (hardware code), played with aplay.

On the device named in MTB_AUDIO if set; a device with CARD=... gets its volume
set first.
"""

import os
import queue
import subprocess
import threading
from pathlib import Path

VOLUME = "70%"  # of the sound card
FOLDER = Path(__file__).parents[1] / "sounds"

waiting = queue.Queue()


def play(name):
    """Play sounds/<name>.wav after the ones before it; the game does not wait."""
    waiting.put(name)


def start():
    threading.Thread(target=_run, daemon=True).start()


def _run():
    # one at a time: the sound card takes only one player
    while True:
        _play(waiting.get())


def _play(name):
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
            command + [FOLDER / f"{name}.wav"],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except (OSError, subprocess.TimeoutExpired):
        pass  # no aplay or amixer: the game goes on
