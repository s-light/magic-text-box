"""The dial: a safe code on the rotary knob. Turn, then push to try it."""

from chapters.base import Chapter

# detents per direction: positive is to the right. The text must say the same.
CODE = [5, -3, 2]


class Dial(Chapter):
    name = "dial"

    def __init__(self, game):
        super().__init__(game)
        self.turns = []  # since the last push, one entry per direction

    def start(self):
        self.game.say(self.t("task"))

    def turn(self, step):
        if self.turns and (self.turns[-1] > 0) == (step > 0):
            self.turns[-1] += step
        else:
            self.turns.append(step)

    def push(self):
        turns, self.turns = self.turns, []
        if not turns:
            return "green"  # ready: nothing turned yet
        if turns != CODE:
            return "orange"
        self.game.done()
        return "green"

    def success(self):
        self.game.say(self.t("success"))
