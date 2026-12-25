"""The Wesen whisper something: the thing they mean goes on the reader."""

from chapters.base import Chapter
from texts import t

GOLD = "6CECA204"


class Whisper(Chapter):
    name = "whisper"

    def start(self):
        self.game.sound("de_gold")
        # self.game.say(self.t("hint"))

    def tag(self, uid):
        if uid != GOLD:
            return False
        self.game.say(t("tag_gold"))
        self.game.done()
        return True

    def success(self):
        self.game.effect("blink")
