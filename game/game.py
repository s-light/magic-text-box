"""
Game logic.

No hardware code and no sentences in here.
"""

import re

from texts import t

LAMPS = (1, 2, 3, 4)
GREETING_ORDER = (4, 1, 3, 2)
# so that the name fits on a line of the slip
NAME_LENGTH = 16
BYE = ("tschüss", "tschüß", "tschuess", "tschau", "leave", "bye", "close", "exit")

# what arrow, Delete or function keys type: not part of a command or name
KEY_CODES = re.compile(r"\x1b(\[\[?[0-9;]*[~A-Za-z]|O[A-Za-z])?")

# tag number: its text in the language file
TAGS = {
    "C4439E04": "format_test",
    "6CECA204": "tag_gold",
    "6C2CA304": "tag_artifact",
    "793EA204": "tag_not_useful",
}


class Game:
    def __init__(
        self,
        say,
        led,
        progress=None,
        save=lambda progress: None,
        sound=lambda name: None,
        effect=lambda name: None,
    ):
        self.say = say
        self.led = led
        self.save = save
        self.sound = sound
        self.effect = effect  # a short show of the four lamps
        # kept: the names, and who of them has solved the puzzle
        progress = progress or {}
        self.known_names = set(progress.get("names", []))
        self.solved_by = set(progress.get("solved_by", []))
        self._clear()

    def restore(self, progress):
        """Saved progress that arrives late, merged with what happened since."""
        names = set(progress.get("names", []))
        solved_by = set(progress.get("solved_by", []))
        new = bool(self.known_names - names or self.solved_by - solved_by)
        self.known_names |= names
        self.solved_by |= solved_by
        self.solved = self.solved or self.name in self.solved_by
        if new:
            self._save()

    def _save(self):
        self.save(
            {"names": sorted(self.known_names), "solved_by": sorted(self.solved_by)}
        )

    def _lamps(self, on):
        for n in LAMPS:
            self.led(n, on)

    def _clear(self):
        """Forget the visitor."""
        self.name = None  # also if the visitor skipped the question
        self.solved = False  # by this visitor
        self.asked_name = False  # waiting for the answer
        self.seen_note = False
        self.greeted = 0  # number of correct greetings in a row
        self.used = False  # something typed since the welcome
        self.asleep = False  # the next line wakes the station

    def start(self):
        self._clear()
        question = t("who" if self.known_names else "welcome1")
        self.say(t("welcome0") + "\n" + question)
        self.asked_name = True

    def reset(self):
        """Make room for the next visitor, without printing a new welcome yet."""
        self._clear()
        self._lamps(False)
        self.asleep = True

    def handle(self, line):
        if self.asleep:
            self.start()  # any line, also an empty one
            return
        # no control characters: they could steer the printer or terminal
        line = "".join(c for c in KEY_CODES.sub("", line) if c.isprintable())
        words = line.lower().split()
        if not words:
            return
        command, args = words[0], words[1:]
        self.used = True
        if command in BYE:
            self.reset()
            self.say(t("bye"))
            return
        if self.asked_name:
            self.asked_name = False
            # a player who starts with a command skips the question
            if command not in ("hilfe", "schauen") and not command.startswith("licht"):
                self._greet(line)
                return
        if command == "hilfe":
            self.say(t("help_light" if self.seen_note else "help"))
        elif command == "schauen":
            self.seen_note = True
            self.say(t("look"))
        elif command.startswith("licht"):
            # also accept "licht3"
            number = command[len("licht") :]
            self._light([number] + args if number else args)
        else:
            self.say(t("unknown"))

    def tag(self, uid):
        """An object was put on the reader. Not typed input: an open name
        question stays open."""
        if self.asleep:
            self.start()
        self.used = True
        self.say(t(TAGS.get(uid, "tag_unknown")))
        # if uid is ``

    def _greet(self, line):
        name = line.strip()[:NAME_LENGTH]
        self.name = name.casefold()
        self.solved = self.name in self.solved_by
        key = "welcome_back" if self.name in self.known_names else "welcome2"
        if key == "welcome2":
            self.effect("flash")
            self.known_names.add(self.name)
            self._save()
        self.say(t(key).replace("{name}", name))

    def _light(self, args):
        if len(args) != 1 or args[0] not in [str(n) for n in LAMPS]:
            self.say(t("no_such_lamp"))
            return
        lamp = int(args[0])
        if self.solved:
            # only a blink: afterwards the lamps are as before
            self.say(t("already_solved"))
            self.effect("blink")
        elif lamp != GREETING_ORDER[self.greeted]:
            self.greeted = 0
            self._lamps(False)
            self.say(t("scared"))
        else:
            self.led(lamp, True)
            self.greeted += 1
            self.sound("rascheln")
            if self.greeted < len(GREETING_ORDER):
                self.say(t("greeted"))
            else:
                self.solved = True
                if self.name:
                    self.solved_by.add(self.name)
                    self._save()
                self.sound("de_gold")
                self.say(t("solved"))
