"""Style marks in the texts, turned into what the output understands."""

import re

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
    return _replace(text, lambda m: m[2])


def ansi(text):
    def render(m):
        on, off = ANSI[m[1]]
        return f"\x1b[{on}m{m[2]}\x1b[{off}m"

    return _replace(text, render)
