"""APA102 LEDs on SPI (hardware code): the bytes on the wire."""

BRIGHTNESS = 8  # 0 to 31, for all LEDs


def frame(colors):
    """The bytes for the whole strip; colors holds (red, green, blue) per LED."""
    data = bytearray(4)  # start frame
    for red, green, blue in colors:
        data += bytes((0xE0 | BRIGHTNESS, blue, green, red))
    # end frame: extra clock pulses push the data through to the last LED
    data += bytes(4 + len(colors) // 16)
    return bytes(data)
