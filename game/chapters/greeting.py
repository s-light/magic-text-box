"""Greet the four Wesen behind the lamps in the right order."""

import re

from chapters.base import LAMPS, Chapter

GREETING_ORDER = (4, 1, 3, 2)
# how to greet a lamp: "hallo 3" or "hallo3"
GREETING = re.compile(r"(licht|hi|hello|hallo|wesen)(\d*)$")


def lamp_of(words):
    """(is it a greeting, the lamp's number or None) of a typed line."""
    match = GREETING.match(words[0])
    if not match:
        return False, None
    args = ([match[2]] if match[2] else []) + words[1:]
    if len(args) != 1 or args[0] not in [str(n) for n in LAMPS]:
        return True, None
    return True, int(args[0])


class Greeting(Chapter):
    name = "greeting"

    def __init__(self, game):
        super().__init__(game)
        self.greeted = 0  # number of correct greetings in a row

    def start(self):
        self.game.say(self.t("look"))

    def help(self):
        return self.t("help")

    def command(self, words):
        lamp = lamp_of(words)[1]
        if lamp is None:
            return None
        if lamp != GREETING_ORDER[self.greeted]:
            self.greeted = 0
            for n in LAMPS:
                self.game.led(n, False)
            # explained once, after that the pixel is enough
            if self.game.once("scared"):
                self.game.say(self.t("scared"))
            return "orange"
        self.game.led(lamp, True)
        self.greeted += 1
        self.game.sound("rascheln")
        # the lit lamp is answer enough until all four are awake
        if self.greeted == len(GREETING_ORDER):
            self.game.done()
        return "green"

    def success(self):
        # self.game.say(self.t("success"))
        self.game.effect("blink")

    def after(self, words):
        if lamp_of(words)[1] is None:
            return None
        # only a blink: afterwards the lamps are as before
        # self.game.say(self.t("already_solved"))
        self.game.effect("blink")
        return "green"
