"""Pixel memory: pixels light up on a matrix that matches the number pad, the
visitor types those keys. Every round has one more; after a mistake the same
pattern is shown again.

The chapter only says what to show: matrix() takes (seconds, cells) pairs and
the hardware does the timing. Cells are numbered row by row from the top left.
"""

import random

from chapters.base import Chapter

# the number pad as a 4 x 5 matrix; "" is Enter, which sends the answer
# "#" is the NumLock key, see board/numlock.map
KEYPAD = (
    ("#", "/", "*", "-"),
    ("7", "8", "9", "+"),
    ("4", "5", "6", "+"),
    ("1", "2", "3", ""),
    ("0", "0", ".", ""),
)
CELLS = {}  # key: its cells; some keys are two cells big
for y, row in enumerate(KEYPAD):
    for x, key in enumerate(row):
        if key:
            CELLS.setdefault(key, []).append(y * len(row) + x)

FIRST = 2  # pixels in the first round
PAUSE = 1.5  # seconds before a pattern follows an answer


class Pixels(Chapter):
    """All pixels at once, the keys in any order."""

    name = "pixels"
    last = 8  # pixels in the last round

    def __init__(self, game):
        super().__init__(game)
        self.random = random.Random()
        self.length = FIRST
        self.keys = []  # the pattern waiting for its answer

    def start(self):
        self.game.say(self.t("intro"))

    def help(self):
        return self.t("help")

    def extra(self):
        """The first round is shown longer, the second a bit: 2, 1, then 0."""
        return max(0, FIRST + 2 - self.length)

    def frames(self):
        cells = {cell for key in self.keys for cell in CELLS[key]}
        return [(2 + 0.4 * len(self.keys) + self.extra(), cells)]

    def right(self, typed):
        return sorted(typed) == sorted(self.keys)

    def next_pattern(self, pause=0):
        self.keys = self.random.sample(sorted(CELLS), self.length)
        self.show(pause)

    def show(self, pause=0):
        self.game.matrix([(pause, set())] + self.frames())

    def command(self, words):
        if words == ["los"]:
            self.next_pattern()
            return "green"
        # the German number pad types a comma for the dot
        typed = "".join(words).replace(",", ".")
        if not self.keys or not all(key in CELLS for key in typed):
            return None
        if not self.right(list(typed)):
            self.show(PAUSE)  # the same pattern once more
            return "orange"
        if self.length == self.last:
            self.game.matrix([])
            self.game.done()
        else:
            self.length += 1
            self.next_pattern(PAUSE)
        return "green"

    def success(self):
        self.game.say(self.t("success"))
