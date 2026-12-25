"""Pixel memory in order: one pixel after the other, typed in the same order."""

from chapters.pixels import CELLS, Pixels

ON, OFF = 0.8, 0.3  # seconds per pixel, and dark between two


class PixelOrder(Pixels):
    name = "pixel_order"
    last = 10

    def frames(self):
        frames = []
        for key in self.keys:
            frames += [(ON + 0.2 * self.extra(), set(CELLS[key])), (OFF, set())]
        return frames

    def right(self, typed):
        return typed == self.keys
