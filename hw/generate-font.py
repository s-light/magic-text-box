#!/usr/bin/env python3
"""Run on the laptop (needs Pillow) after the font has changed: turns the script
font into the dot patterns the printer takes, in game/mystic_font.json.

    python3 hw/generate-font.py path/to/s-light_mystic_worlds.otf
"""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 36, 64  # dots; the height must be a multiple of 8
BOLD = 2.0  # extra stroke thickness in dots: thin lines break up on paper
# upper and lower case look the same in this font: lowercase is enough
CHARS = "abcdefghijklmnopqrstuvwxyz0123456789äöü.,:;+-*&"
SIZE, CANVAS, ORIGIN = 400, (1000, 900), (250, 250)


def draw(font, char, stroke=0):
    image = Image.new("L", CANVAS, 0)
    ImageDraw.Draw(image).text(
        ORIGIN, char, font=font, fill=255, stroke_width=stroke, stroke_fill=255
    )
    return image


def main():
    font = ImageFont.truetype(sys.argv[1], SIZE)
    boxes = {c: draw(font, c).getbbox() for c in CHARS}
    top = min(box[1] for box in boxes.values())
    bottom = max(box[3] for box in boxes.values())
    scale = (HEIGHT - 2) / (bottom - top)  # one baseline and size for all
    stroke = round(BOLD / scale / 2)
    glyphs = {}
    for char, (left, _, right, _) in boxes.items():
        # only letters too wide for the cell are squeezed
        width = max(WIDTH / scale, right - left + 2 * stroke + 4)
        x, y = (left + right) / 2, (top + bottom) / 2
        box = (x - width / 2, y - HEIGHT / scale / 2,
               x + width / 2, y + HEIGHT / scale / 2)
        cell = draw(font, char, stroke).resize((WIDTH, HEIGHT), Image.BOX, box=box)
        # column by column, each from top to bottom, the top dot in the high bit
        data = bytearray()
        for column in range(WIDTH):
            for row in range(0, HEIGHT, 8):
                data.append(sum(
                    0x80 >> bit for bit in range(8)
                    if cell.getpixel((column, row + bit)) > 80
                ))
        glyphs[char] = data.hex()
    path = Path(__file__).parent.parent / "game" / "mystic_font.json"
    path.write_text(
        json.dumps({"width": WIDTH, "height": HEIGHT, "glyphs": glyphs},
                   ensure_ascii=False, indent=0) + "\n",
        encoding="utf-8",
    )
    print(f"{len(glyphs)} characters written to {path}")


if __name__ == "__main__":
    main()
