"""Decipher a word printed in the script font, with the translation chart."""

from chapters.base import Chapter


class Cipher(Chapter):
    name = "cipher"

    def start(self):
        self.game.say(self.t("task").replace("{word}", self.t("word")))

    def help(self):
        return self.t("help")

    def command(self, words):
        if " ".join(words) != self.t("word").lower():
            return None
        self.game.done()
        return "green"

    def success(self):
        self.game.say(self.t("success"))
