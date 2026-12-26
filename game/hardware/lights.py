"""The lights on the APA102 strip (hardware code), drawn in the background.

The strip is split into areas, each with a start index and a length (0 is the first LED).
The live-sign areas left and right of the status area show a slow plasma: the box is alive, very dimly
while nobody is there. The status area shows whether a line was understood, as comets running from its
center outward. The matrix matches the number pad. The lamps fade in and out.
Adafruit's CircuitPython PixelBuf (vendor/) holds the colors.
"""

import math
import os
import sys
import threading
from pathlib import Path
from typing import NamedTuple

sys.path.append(str(Path(__file__).parents[1] / "vendor"))

from adafruit_pixelbuf import PixelBuf  # noqa: E402

from hardware import apa102  # noqa: E402


class Area(NamedTuple):
    start: int  # index of the first LED
    length: int

    def indices(self):
        return range(self.start, self.start + self.length)


# the LEDs before index 10 are hidden inside the box and stay dark
LIVE_LEFT = Area(10, 10)
STATUS_AREA = Area(20, 20)
LIVE_RIGHT = Area(40, 10)
LAMPS = Area(50, 4)
MATRIX = Area(54, 20)  # 4 x 5, row by row; ends with LED 74, the last one

# more than are connected, so that every LED on the strip gets switched off
PIXELS = 100
FRAME_SECONDS = 0.03

LAMP_COLOR = (255, 140, 20)  # warm yellow: red, green, blue
FADE_SECONDS = 0.6  # a lamp going on or off
EFFECT_FADE_SECONDS = 0.15  # effects are quicker than a lamp going on or off
# name: (seconds, level of all four lamps), then each lamp is as before
EFFECTS = {
    "flash": ((0.3, 1.0),),
    "blink": ((0.3, 1.0), (0.2, 0.0), (0.3, 1.0), (0.2, 0.0)),
}

PLASMA_COLORS = ((60, 20, 200), (20, 200, 160))  # violet blue to sea green
PLASMA_SPEED = 1.0  # higher is faster
# brightness of the plasma, 0 to 1
LIVE_AWAKE = 0.6
LIVE_IDLE = 0.06
LIVE_FADE_SECONDS = 1.5  # between the two

MATRIX_COLOR = (120, 120, 255)

GREEN, RED, ORANGE, DARK = (0, 255, 0), (255, 0, 0), (255, 70, 0), (0, 0, 0)
# name: (color, seconds per comet, comets one after the other)
STATUS = {
    "green": (GREEN, 0.8, 3),
    "red": (RED, 0.8, 3),
    "orange": (ORANGE, 0.4, 3),
}
TAIL = 6  # LEDs


def scaled(color, level):
    return tuple(int(part * level) for part in color)


def plasma(x, t):
    """The color of the live-sign at strip index x after t seconds."""
    wave = (
        math.sin(x * 0.55 + t * 1.3)
        + math.sin(x * 0.23 - t * 0.8)
        + math.sin(x * 0.11 + t * 0.5)
    )
    mix = 0.5 + wave / 6  # 0 to 1
    low, high = PLASMA_COLORS
    color = [a + (b - a) * mix for a, b in zip(low, high)]
    return scaled(color, 0.25 + 0.75 * mix)


def comets(color, seconds, count):
    """A color per LED of the status area, per frame. Two mirrored comets."""
    half = STATUS_AREA.length // 2
    # how far each LED is from the center
    distance = [
        i - half if i >= half else half - 1 - i for i in range(STATUS_AREA.length)
    ]
    steps = round(seconds / FRAME_SECONDS)
    frames = []
    for step in range(1, steps + 1):
        head = step / steps * (half + TAIL)  # ends with the tail gone
        frames.append(
            [
                scaled(color, (1 - (head - d) / TAIL) ** 2)
                if 0 <= head - d < TAIL
                else DARK
                for d in distance
            ]
        )
    return frames * count


class Pixels(PixelBuf):
    """A strip on a device such as /dev/spidev0.0."""

    def __init__(self, path, size):
        super().__init__(size, byteorder="RGB")
        self.path = path
        self.failing = False

    def _transmit(self, buffer):
        colors = [buffer[i : i + 3] for i in range(0, len(buffer), 3)]
        try:
            fd = os.open(self.path, os.O_WRONLY)
            try:
                os.write(fd, apa102.frame(colors))
            finally:
                os.close(fd)
            self.failing = False
        except OSError as error:  # the game must go on without the lights
            if not self.failing:  # once, not at every frame
                print(f"LEDs: {error}", file=sys.stderr)
                self.failing = True


class Lights:
    def __init__(self, path):
        self.pixels = Pixels(path, PIXELS)
        self.seconds = 0.0  # where the plasma is
        self.live_target = LIVE_IDLE
        self.live_level = LIVE_IDLE
        self.target = [0.0] * LAMPS.length
        self.level = [0.0] * LAMPS.length
        self.frames = []  # the rest of the running effect, a level per frame
        self.comets = []  # status area: the frames still to show
        self.cells = []  # matrix: the lit cells per frame still to show
        self.stopping = threading.Event()
        self.thread = None

    def lamp(self, n, on):
        """Lamp 1 is the first LED of the lamp area."""
        self.target[n - 1] = 1.0 if on else 0.0

    def visitor(self, here):
        self.live_target = LIVE_AWAKE if here else LIVE_IDLE

    def status(self, name):
        self.comets = comets(*STATUS[name])

    def matrix(self, frames):
        """(seconds, lit cells) one after the other, then dark."""
        self.cells = [
            cells
            for seconds, cells in frames
            for _ in range(round(seconds / FRAME_SECONDS))
        ]

    def effect(self, name):
        self.frames = [
            level
            for seconds, level in EFFECTS[name]
            for _ in range(round(seconds / FRAME_SECONDS))
        ]

    def step(self):
        """Draw one frame."""
        self._draw_live()
        self._draw_status()
        self._draw_matrix()
        self._draw_lamps()
        self.pixels.show()

    def _draw_live(self):
        self.seconds += FRAME_SECONDS
        change = (LIVE_AWAKE - LIVE_IDLE) * FRAME_SECONDS / LIVE_FADE_SECONDS
        self.live_level += max(-change, min(change, self.live_target - self.live_level))
        t = self.seconds * PLASMA_SPEED
        for area in (LIVE_LEFT, LIVE_RIGHT):
            for i in area.indices():
                self.pixels[i] = scaled(plasma(i, t), self.live_level)

    def _draw_status(self):
        frames = self.comets  # status() may replace the list meanwhile
        colors = frames.pop(0) if frames else [DARK] * STATUS_AREA.length
        for i, color in zip(STATUS_AREA.indices(), colors):
            self.pixels[i] = color

    def _draw_matrix(self):
        cells = self.cells
        lit = cells.pop(0) if cells else ()
        for cell, i in enumerate(MATRIX.indices()):
            self.pixels[i] = MATRIX_COLOR if cell in lit else DARK

    def _draw_lamps(self):
        frames = self.frames  # effect() may replace the list meanwhile
        if frames:
            targets = [frames.pop(0)] * LAMPS.length
            change = FRAME_SECONDS / EFFECT_FADE_SECONDS
        else:
            targets = self.target
            change = FRAME_SECONDS / FADE_SECONDS
        for n, (i, target) in enumerate(zip(LAMPS.indices(), targets)):
            level = self.level[n]
            level += max(-change, min(change, target - level))
            self.level[n] = level
            self.pixels[i] = scaled(LAMP_COLOR, level)

    def start(self):
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def off(self):
        """Stop drawing and switch every LED off."""
        self.stopping.set()
        if self.thread:
            self.thread.join()  # or it would draw over the dark strip
        self.pixels.fill(0)
        self.pixels.show()

    def _run(self):
        while not self.stopping.is_set():
            self.step()
            self.stopping.wait(FRAME_SECONDS)
