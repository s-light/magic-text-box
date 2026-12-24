"""Style marks in the texts, turned into what the output understands.

!!CUT!! cuts the paper off, !!CUTHANG!! leaves it hanging by a small strip.
In a terminal both show as a cutting line.

§§text§§, on a line of its own, prints in the owner's script font; a terminal
shows the plain text.
"""

import json
import re
import textwrap
from pathlib import Path

# mark: (line in a terminal, ESC/POS command). The lines are as wide as the slip.
# "GS V m 0" feeds to the knife, then cuts: m = 65 fully, 66 partially.
CUTS = {
    "!!CUT!!": ("- " * 11 + "8< cut here " + "- " * 11, b"\x1dVA\x00"),
    "!!CUTHANG!!": ("- " * 9 + "8< cut, left hanging" + " -" * 9, b"\x1dVB\x00"),
}
CUT_MARK = re.compile("(" + "|".join(CUTS) + ")")
# ESC @ resets the printer, ESC SYN 1 selects the compressed font (56 columns)
PRINTER_SETUP = b"\x1b@\x1b\x16\x01"
# the script font, see hw/generate-font.py
FONT = json.loads(
    (Path(__file__).parent / "mystic_font.json").read_text(encoding="utf-8")
)
SCRIPT = re.compile(r"§§(.+?)§§")
# with the line end: the printer cannot mix both fonts on one line
SCRIPT_LINE = re.compile(SCRIPT.pattern + r"\n?")
SCRIPT_COLUMNS = 15  # 36 dots each; a 16th already wraps on the A799
# ESC % n: characters from the ones defined here (1) or the printer's own (0)
SCRIPT_ON, SCRIPT_OFF = "\x1b%\x01", "\x1b%\x00"
# the printer's code page after a reset
CODE_PAGE = "cp437"

# The print head sits low in the printer: after an answer the paper is fed on,
# so that its last line can be read. In dots, 8 to a millimeter; "ESC J n"
# takes at most 255. The cutter is 144 dots above the head.
FEED_DOTS = 140
FEED = b"\x1bJ" + bytes([FEED_DOTS])

# mark: (on, off) as ANSI terminal codes
ANSI = {
    "**": ("1", "22"),  # bold
    "//": ("3", "23"),  # italic
    "__": ("4", "24"),  # underline
    "~~": ("9", "29"),  # strike through
    "^^": ("1", "22"),  # tall: terminals cannot, so bold
    "##": ("7", "27"),  # white on black
}
# mark: (on, off) as ESC/POS commands. The A799 cannot strike through, so
# "~~" prints as plain text.
ESCPOS = {
    "**": (b"\x1bE\x01", b"\x1bE\x00"),  # bold
    "//": (b"\x1bI\x01", b"\x1bI\x00"),  # italic
    "__": (b"\x1b-\x01", b"\x1b-\x00"),  # underline
    "~~": (b"", b""),
    "^^": (b"\x1d!\x01", b"\x1d!\x00"),  # tall: double height, same width
    "##": (b"\x1dB\x01", b"\x1dB\x00"),  # white on black
}
# a pair on one line; a single mark stays visible as it is
PAIR = re.compile(r"(\*\*|//|__|~~|\^\^|##)(.+?)\1")


def _replace(text, render):
    count = 1
    while count:  # again for styles inside styles
        text, count = PAIR.subn(render, text)
    return text


def _cut_lines(text):
    return CUT_MARK.sub(lambda m: CUTS[m[1]][0], text)


def plain(text):
    return _cut_lines(SCRIPT.sub(r"\1", _replace(text, lambda m: m[2])))


def _script_text(text):
    """As it is printed: the font has one case only, and no sharp s."""
    return text.lower().replace("ß", "ss")


def _script_lines(match):
    lines = textwrap.wrap(_script_text(match[1]), SCRIPT_COLUMNS)
    return SCRIPT_ON + "\n".join(lines) + "\n" + SCRIPT_OFF


def _script_font(text):
    """The commands that define the characters the slip needs (ESC @ forgets
    them), with "1F 26 rows first last columns data" for each one."""
    used = set("".join(_script_text(t) for t in SCRIPT.findall(text)))
    data = b""
    for char in sorted(used & FONT["glyphs"].keys()):
        code = char.encode(CODE_PAGE)
        data += b"\x1f&" + bytes([FONT["height"]]) + code + code
        data += bytes([FONT["width"]]) + bytes.fromhex(FONT["glyphs"][char])
    return data


def printer(text):
    """The bytes for one slip on the printer."""

    def render(m):
        on, off = ESCPOS[m[1]]
        return on.decode("ascii") + m[2] + off.decode("ascii")

    parts = CUT_MARK.split(text)  # text, mark, text, mark, ..., text
    data = PRINTER_SETUP + _script_font(text)
    for i, part in enumerate(parts):
        if i % 2:
            data += CUTS[part][1]
        else:
            part = SCRIPT_LINE.sub(_script_lines, _replace(part, render))
            data += part.encode(CODE_PAGE, "replace")
    # a cut feeds by itself, and nothing but line ends may follow it
    if len(parts) > 1 and not parts[-1].strip():
        return data[: len(data) - len(parts[-1])]
    return data + b"\n" + FEED


def ansi(text):
    def render(m):
        on, off = ANSI[m[1]]
        return f"\x1b[{on}m{m[2]}\x1b[{off}m"

    return _cut_lines(SCRIPT.sub(r"\1", _replace(text, render)))
