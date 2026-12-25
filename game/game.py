"""
Game logic: the station, its visitors and the way through the chapters.

The puzzles are in chapters/. No hardware code and no sentences in here.
"""

import re

from chapters import CHAPTERS
from chapters.base import LAMPS
from chapters.greeting import GREETING
from texts import t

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
        status=lambda color: None,
        matrix=lambda frames: None,
    ):
        self.say = say
        self.led = led
        self.save = save
        self.sound = sound
        self.effect = effect  # a short show of the four lamps
        self.status = status  # the pixel at the keyboard: green, red, orange
        self.matrix = matrix
        # kept: the names, "chapter:name" solved and "key:name" already said
        progress = progress or {}
        self.known_names = set(progress.get("names", []))
        self.solved = set(progress.get("done", []))
        self.told = set(progress.get("told", []))
        self.skipped = set()  # chapters left out, see skip_to
        self._clear()

    def restore(self, progress):
        """Saved progress that arrives late, merged with what happened since."""
        names = set(progress.get("names", []))
        solved = set(progress.get("done", []))
        told = set(progress.get("told", []))
        new = bool(self.known_names - names or self.solved - solved or self.told - told)
        self.known_names |= names
        self.solved |= solved
        self.told |= told
        if new:
            self._save()

    def _save(self):
        self.save(
            {
                "names": sorted(self.known_names),
                "done": sorted(self.solved),
                "told": sorted(self.told),
            }
        )

    def _clear(self):
        """Forget the visitor."""
        self.name = None  # also if the visitor skipped the question
        self.visit = set(self.skipped)  # "chapter" and "key" of this visit
        self.chapters = [chapter(self) for chapter in CHAPTERS]
        self.asked_name = False  # waiting for the answer
        self.used = False  # a visitor is there: typed something or used a tag
        self.asleep = False  # the next line wakes the station

    def _had(self, key, kept):
        return key in self.visit or (self.name and f"{key}:{self.name}" in kept)

    def _note(self, key, kept):
        self.visit.add(key)
        if self.name:  # without a name nothing is kept
            kept.add(f"{key}:{self.name}")
            self._save()

    @property
    def chapter(self):
        """The one the visitor is in, None after the last."""
        for chapter in self.chapters:
            if not self._had(chapter.name, self.solved):
                return chapter
        return None

    def skip_to(self, name):
        """For trying out a chapter: every visitor starts there."""
        names = [chapter.name for chapter in CHAPTERS]
        self.skipped = set(names[: names.index(name)])
        self._clear()

    def once(self, key):
        """True the first time for this visitor."""
        if self._had(key, self.told):
            return False
        self._note(key, self.told)
        return True

    def done(self):
        """The current chapter is solved."""
        chapter = self.chapter
        self._note(chapter.name, self.solved)
        chapter.success()
        if self.chapter:
            self.chapter.start()

    def start(self):
        self._clear()
        question = t("who" if self.known_names else "welcome1")
        self.say(t("welcome0") + "\n" + question)
        self.asked_name = True

    def reset(self):
        """Make room for the next visitor, without printing a new welcome yet."""
        self._clear()
        for n in LAMPS:
            self.led(n, False)
        self.matrix([])
        self.asleep = True

    def handle(self, line):
        if self.asleep:
            self.start()  # any line, also an empty one
            self.used = True  # somebody is there
            return
        typed = bool(line.strip())
        # no control characters: they could steer the printer or terminal
        line = "".join(c for c in KEY_CODES.sub("", line) if c.isprintable())
        words = line.lower().split()
        if not words:
            if typed:  # only arrow keys and the like
                self.status("red")
            return
        command = words[0]
        self.used = True
        if command in BYE:
            self.status("green")
            self.reset()
            self.say(t("bye"))
            return
        if self.asked_name:
            # "hallo" answers the welcome, it is not a name
            if GREETING.match(command):
                self.status("red")
                return
            self.asked_name = False
            # a player who starts with a command skips the question
            if command not in ("hilfe", "schauen"):
                self.status("green")
                self._greet(line)
                return
        self.status(self._command(command, words) or "red")  # no slip for red

    def _command(self, command, words):
        """The status pixel's color, or None if the line was not understood."""
        chapter = self.chapter
        if command == "hilfe":
            self.say(chapter.help() if chapter else t("help"))
            return "green"
        if command == "schauen":
            if chapter:
                return chapter.look()
            self.say(t("all_done"))
            return "green"
        color = chapter.command(words) if chapter else None
        if color:
            return color
        for earlier in self.chapters:
            if earlier is chapter:
                return None
            color = earlier.after(words)
            if color:
                return color

    def turn(self, step):
        """The knob turned by one detent."""
        self._knob(lambda chapter: chapter.turn(step))

    def push(self):
        self._knob(lambda chapter: chapter.push())

    def _knob(self, act):
        if self.asleep:
            self.start()
        self.used = True
        color = self.chapter and act(self.chapter)
        if color:
            self.status(color)

    def tag(self, uid):
        """An object was put on the reader. Not typed input: an open name
        question stays open."""
        if self.asleep:
            self.start()
        self.used = True
        if not (self.chapter and self.chapter.tag(uid)):
            self.say(t(TAGS.get(uid, "tag_unknown")))

    def _greet(self, line):
        name = line.strip()[:NAME_LENGTH]
        self.name = name.casefold()
        if self.name in self.known_names:
            text = t("welcome_back")
        else:
            self.effect("flash")
            self.known_names.add(self.name)
            self._save()
            text = t("welcome.intro")
        self.say(text.replace("{name}", name))
