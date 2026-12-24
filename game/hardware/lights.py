"""The lights on the APA102 strip (hardware code), drawn in the background.

LEDs 1 to 4 are the lamps and fade in and out. LED 5 breathes: the box is alive, very dimly while nobody is there.
LED 6 sits at the keyboard and shows for a moment whether a line was understood.
Effects come from Adafruit's CircuitPython animation library (vendor/).
"""

import os
import sys
import threading
from pathlib import Path

sys.path.append(str(Path(__file__).parents[1] / "vendor"))

from adafruit_led_animation.animation.pulse import Pulse  # noqa: E402
from adafruit_led_animation.helper import PixelSubset  # noqa: E402
from adafruit_pixelbuf import PixelBuf  # noqa: E402

from hardware import apa102  # noqa: E402

LAMP_COLOR = (255, 140, 20)  # warm yellow: red, green, blue
HEART_COLOR = (20, 200, 160)  # sea green
HEART_SECONDS = 5  # one breath
# (lowest, highest) brightness of a breath, 0 to 1
HEART_AWAKE = (0.05, 1.0)
HEART_IDLE = (0.01, 0.06)
FADE_SECONDS = 0.6  # a lamp going on or off
FRAME_SECONDS = 0.03
LAMPS = 4
STATUS_PIXEL = 5  # index: LED 6
MATRIX_FIRST = 6  # index: the 4 x 5 matrix is LED 7 to 26, row by row
MATRIX_PIXELS = 20
MATRIX_COLOR = (120, 120, 255)
GREEN, RED, ORANGE, DARK = (0, 255, 0), (255, 0, 0), (255, 70, 0), (0, 0, 0)
# name: (seconds, color), one after the other, then dark
STATUS = {
    "green": ((3, GREEN),),
    "red": ((3, RED),),
    "orange": ((0.3, ORANGE), (0.3, DARK)) * 3,
}
# more than are connected (74), so that every LED on the strip gets switched off
PIXELS = 100
EFFECT_FADE_SECONDS = 0.15  # effects are quicker than a lamp going on or off
# name: (seconds, level of all four lamps), then each lamp is as before
EFFECTS = {
    "flash": ((0.3, 1.0),),
    "blink": ((0.3, 1.0), (0.2, 0.0), (0.3, 1.0), (0.2, 0.0)),
}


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
        self.heart = Pulse(
            PixelSubset(self.pixels, LAMPS, LAMPS + 1),
            speed=FRAME_SECONDS,
            color=HEART_COLOR,
            period=HEART_SECONDS,
            min_intensity=HEART_IDLE[0],
            max_intensity=HEART_IDLE[1],
        )
        self.target = [0.0] * LAMPS
        self.level = [0.0] * LAMPS
        self.frames = []  # the rest of the running effect, a level per frame
        self.blinks = []  # status pixel: a color per frame still to show
        self.cells = []  # matrix: the lit cells per frame still to show
        self.stopping = threading.Event()
        self.thread = None

    def lamp(self, n, on):
        """Lamp 1 is the first LED of the strip."""
        self.target[n - 1] = 1.0 if on else 0.0

    def visitor(self, here):
        heart = HEART_AWAKE if here else HEART_IDLE
        self.heart.min_intensity, self.heart.max_intensity = heart

    def status(self, name):
        self.blinks = [
            color
            for seconds, color in STATUS[name]
            for _ in range(round(seconds / FRAME_SECONDS))
        ]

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
        frames = self.frames  # effect() may replace the list meanwhile
        if frames:
            targets = [frames.pop(0)] * LAMPS
            change = FRAME_SECONDS / EFFECT_FADE_SECONDS
        else:
            targets = self.target
            change = FRAME_SECONDS / FADE_SECONDS
        for i, target in enumerate(targets):
            level = self.level[i]
            level += max(-change, min(change, target - level))
            self.level[i] = level
            self.pixels[i] = tuple(int(part * level) for part in LAMP_COLOR)
        blinks = self.blinks  # status() may replace the list meanwhile
        self.pixels[STATUS_PIXEL] = blinks.pop(0) if blinks else DARK
        cells = self.cells
        lit = cells.pop(0) if cells else ()
        for i in range(MATRIX_PIXELS):
            self.pixels[MATRIX_FIRST + i] = MATRIX_COLOR if i in lit else DARK
        self.heart.animate(show=False)
        self.pixels.show()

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
