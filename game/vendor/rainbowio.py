"""Stands in for CircuitPython's module."""


def colorwheel(position):
    """The colour at 0 to 255 on the wheel, red to green to blue, as 0xRRGGBB."""
    position = int(position) % 256
    third, step = divmod(position, 85)
    if position == 255:
        third, step = 2, 85
    rising, falling = step * 3, 255 - step * 3
    red, green, blue = ((falling, rising, 0), (0, falling, rising), (rising, 0, falling))[third]
    return red << 16 | green << 8 | blue
