"""What every chapter is made of. No hardware code and no sentences in here."""

from texts import t

LAMPS = (1, 2, 3, 4)


class Chapter:
    """One part of the story. A new one is made for every visitor, so it can
    remember how far this visitor got. The game gives it:

    say, led, sound, effect  the way out, as in Game
    matrix(frames)           show (seconds, cells) pairs on the pixel matrix
    once(key)                True the first time for this visitor's name
    done()                   the chapter is solved: success(), then the next
                             chapter's start()
    """

    name = ""  # of the chapter's files, and in the saved progress

    def __init__(self, game):
        self.game = game

    def t(self, key):
        return t(f"{self.name}.{key}")

    def start(self):
        """The chapter opens, right after the one before it."""

    def look(self):
        """SCHAUEN: what is there now. The status pixel's color."""
        self.start()
        return "green"

    def help(self):
        return t("help")

    def command(self, words):
        """A typed line, in lower case. The status pixel's color, or None if
        it was not understood."""

    def tag(self, uid):
        """An object on the reader. True if it means something here."""

    def turn(self, step):
        """The knob turned by one detent, +1 to the right. A color or None."""

    def push(self):
        """The knob was pushed. A color or None."""

    def success(self):
        """The end of this chapter, not the start of the next."""

    def after(self, words):
        """Like command(), for a line typed once this chapter is solved."""
