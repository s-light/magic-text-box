"""Game logic. No hardware code and no sentences in here."""

from texts import t

LAMPS = (1, 2, 3, 4)
GREETING_ORDER = (4, 1, 3, 2)


class Game:
    def __init__(self, say, led):
        self.say = say
        self.led = led
        self.seen_note = False
        self.greeted = 0  # number of correct greetings in a row
        self.solved = False

    def start(self):
        self.say(t("welcome"))

    def handle(self, line):
        words = line.lower().split()
        if not words:
            return
        command, args = words[0], words[1:]
        if command == "hilfe":
            self.say(t("help_light" if self.seen_note else "help"))
        elif command == "schauen":
            self.seen_note = True
            self.say(t("look"))
        elif command.startswith("licht"):
            # also accept "licht3"
            number = command[len("licht"):]
            self._light([number] + args if number else args)
        else:
            self.say(t("unknown"))

    def _light(self, args):
        if len(args) != 1 or args[0] not in [str(n) for n in LAMPS]:
            self.say(t("no_such_lamp"))
            return
        lamp = int(args[0])
        if self.solved:
            self.led(lamp, True)
            self.say(t("already_solved"))
        elif lamp != GREETING_ORDER[self.greeted]:
            self.greeted = 0
            for n in LAMPS:
                self.led(n, False)
            self.say(t("scared"))
        else:
            self.led(lamp, True)
            self.greeted += 1
            if self.greeted < len(GREETING_ORDER):
                self.say(t("greeted"))
            else:
                self.solved = True
                self.say(t("solved"))
