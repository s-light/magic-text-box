"""APA102 LEDs on SPI (hardware code). Lamp 1 is the first LED of the strip."""

import os
import sys

COLOR = (255, 140, 20)  # warm yellow: red, green, blue
BRIGHTNESS = 8  # 0 to 31


def frame(lit):
    """The bytes for the whole strip; lit holds True or False for each LED."""
    data = bytearray(4)  # start frame
    for on in lit:
        red, green, blue = COLOR if on else (0, 0, 0)
        data += bytes((0xE0 | BRIGHTNESS, blue, green, red))
    # end frame: extra clock pulses push the data through to the last LED
    data += bytes(4 + len(lit) // 16)
    return bytes(data)


class Strip:
    """Writes to a device such as /dev/spidev0.0."""

    def __init__(self, path):
        self.path = path
        self.failing = False

    def show(self, lit):
        try:
            fd = os.open(self.path, os.O_WRONLY)
            try:
                os.write(fd, frame(lit))
            finally:
                os.close(fd)
            self.failing = False
        except OSError as error:  # the game must go on without the lights
            if not self.failing:  # once, not at every change
                print(f"LEDs: {error}", file=sys.stderr)
                self.failing = True
