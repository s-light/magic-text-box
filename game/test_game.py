import unittest

from game import Game
from texts import TEXT, t


class GameTest(unittest.TestCase):
    def setUp(self):
        self.said = []
        self.lamps = {}
        self.game = Game(self.said.append, self.lamps.__setitem__)

    def play(self, *lines):
        for line in lines:
            self.game.handle(line)

    def test_solve(self):
        self.play("licht 4", "LICHT 1", "licht3", "  licht  2 ")
        self.assertEqual(self.said[-1], t("solved"))
        self.assertEqual(self.lamps, {1: True, 2: True, 3: True, 4: True})

    def test_wrong_lamp_starts_over(self):
        self.play("licht 4", "licht 2")
        self.assertEqual(self.said[-1], t("scared"))
        self.assertFalse(any(self.lamps.values()))
        self.play("licht 4", "licht 1", "licht 3", "licht 2")
        self.assertEqual(self.said[-1], t("solved"))

    def test_bad_input_keeps_progress(self):
        self.play("licht 4", "licht", "licht 9", "licht 1 2", "xyz", "")
        self.assertEqual(self.game.greeted, 1)

    def test_help_shows_light_after_looking(self):
        self.play("hilfe", "schauen", "hilfe")
        self.assertEqual(self.said, [t("help"), t("look"), t("help_light")])

    def test_lines_fit_the_slip(self):
        for key, by_lang in TEXT.items():
            for text in by_lang.values():
                for line in text.splitlines():
                    self.assertLessEqual(len(line), 32, f"{key}: {line}")


if __name__ == "__main__":
    unittest.main()
