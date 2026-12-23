"""Style marks in the texts, turned into what the output understands.

!!CUT!! cuts the paper; in a terminal it shows as a cutting line.
"""

import re

CUT = "!!CUT!!"
CUT_LINE = "- " * 11 + "8< cut here " + "- " * 11  # as wide as the slip
# ESC/POS "GS V 66 0": feed to the knife, then a partial cut
PRINTER_CUT = b"\x1dVB\x00"
# until the printer's code page is set up
ASCII = str.maketrans(
    {"ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue", "ß": "ss"}
)

# mark: (on, off) as ANSI terminal codes. The printer will need its own table.
ANSI = {
    "**": ("1", "22"),  # bold
    "//": ("3", "23"),  # italic
    "__": ("4", "24"),  # underline
    "~~": ("9", "29"),  # strike through
    "^^": ("1", "22"),  # tall: terminals cannot, so bold
    "##": ("7", "27"),  # white on black
}
# a pair on one line; a single mark stays visible as it is
PAIR = re.compile(r"(\*\*|//|__|~~|\^\^|##)(.+?)\1")


def _replace(text, render):
    count = 1
    while count:  # again for styles inside styles
        text, count = PAIR.subn(render, text)
    return text


def plain(text):
    return _replace(text, lambda m: m[2]).replace(CUT, CUT_LINE)


def printer(text):
    """The bytes for one slip on the printer. Styles are left out for now."""
    parts = text.split(CUT)
    return PRINTER_CUT.join(
        _replace(part, lambda m: m[2]).translate(ASCII).encode("ascii", "replace")
        for part in parts
    ) + (b"\n" if parts[-1] else b"")


def ansi(text):
    def render(m):
        on, off = ANSI[m[1]]
        return f"\x1b[{on}m{m[2]}\x1b[{off}m"

    return _replace(text, render).replace(CUT, CUT_LINE)
