"""Waking the station: the visitor learns to type and to look around.

Waking and the name question happen at every visit and are the game's own. A new
name then gets this chapter's opening; looking around solves it.
"""

from chapters.base import Chapter


class Welcome(Chapter):
    name = "welcome"

    def look(self):
        self.game.done()
        return "green"
