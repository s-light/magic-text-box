import unittest
from pathlib import Path

import style
from chapters.pixels import CELLS
from game import NAME_LENGTH, TAGS, Game
from texts import TEXT, t

LINE_LENGTH = 56  # A799, compressed font on 80 mm paper


class RestoreTest(unittest.TestCase):
    def test_late_progress_is_merged(self):
        saved, lit = [], {}
        game = Game(lambda text: None, lit.__setitem__, save=saved.append)
        game.start()
        game.handle("Old")  # typed before the stick was there
        game.known_names = {"new"}
        saved.clear()
        game.restore({"names": ["old"], "done": ["welcome:old"]})
        self.assertEqual(game.chapter.name, "greeting")
        self.assertEqual(lit, {})  # the lamps stay dark
        self.assertEqual(saved, [{"names": ["new", "old"], "done": ["welcome:old"], "told": []}])


class GameTest(unittest.TestCase):
    def setUp(self):
        self.said = []
        self.lamps = {}
        self.pixel = []
        self.game = Game(
            self.said.append, self.lamps.__setitem__, status=self.pixel.append
        )

    def play(self, *lines):
        for line in lines:
            self.game.handle(line)

    def to_greeting(self):
        """Look around: the welcome chapter is solved."""
        self.play("schauen")
        self.said.clear()
        self.pixel.clear()

    def first_welcome(self):
        return t("welcome0") + "\n" + t("welcome1")

    def test_known_name_gets_the_short_greeting(self):
        self.game.start()
        self.play("Kim", "tschüss", "", "kim")
        self.assertEqual(self.said[-1], t("welcome_back").replace("{name}", "kim"))
        self.play("tschüss", "", "Alex")
        self.assertEqual(self.said[-1], t("welcome.intro").replace("{name}", "Alex"))

    def test_progress_survives_a_restart(self):
        saved = []
        game = Game(self.said.append, self.lamps.__setitem__, save=saved.append)
        game.start()
        for line in ("Kim", "schauen", "hallo 4", "hallo 1", "hallo 3", "hallo 2"):
            game.handle(line)
        self.lamps.clear()
        game = Game(self.said.append, self.lamps.__setitem__, saved[-1])
        self.assertEqual(self.lamps, {})  # dark after a restart
        game.start()
        game.handle("kim")
        self.assertEqual(game.chapter.name, "whisper")
        said = len(self.said)
        game.handle("hallo 2")  # only a blink, no slip
        self.assertEqual(len(self.said), said)
        self.assertEqual(self.lamps, {})
        game.reset()
        self.assertEqual(self.lamps, {1: False, 2: False, 3: False, 4: False})

    def test_bad_input_lights_red_and_prints_nothing(self):
        self.to_greeting()
        self.play("xyz", "licht 9", "licht", "\x1b[A")
        self.assertEqual(self.said, [])
        self.assertEqual(self.pixel, ["red"] * 4)
        self.play("")  # just Enter: nothing to judge
        self.assertEqual(len(self.pixel), 4)

    def test_greeting_a_lamp_prints_nothing(self):
        self.to_greeting()
        self.play("licht 4", "licht 1", "licht 3")
        self.assertEqual(self.said, [])
        self.assertEqual(self.pixel, ["green"] * 3)
        self.play("licht 4")  # wrong order
        self.assertEqual(self.said, [t("greeting.scared")])
        self.assertEqual(self.pixel[-1], "orange")

    def test_husch_is_printed_once_per_name(self):
        self.game.start()
        self.play("Kim", "schauen", "hallo 1", "hallo 1")
        self.assertEqual(self.said.count(t("greeting.scared")), 1)
        self.assertEqual(self.pixel[-2:], ["orange", "orange"])
        self.play("tschüss", "", "kim", "hallo 1")
        self.assertEqual(self.said.count(t("greeting.scared")), 1)
        self.play("tschüss", "", "Alex", "schauen", "hallo 1")
        self.assertEqual(self.said.count(t("greeting.scared")), 2)

    def test_each_name_has_its_own_way(self):
        self.game.start()
        self.play("Kim", "schauen", "hallo 4", "hallo 1", "hallo 3", "hallo 2")
        self.play("tschüss", "", "Alex")
        self.assertEqual(self.game.chapter.name, "welcome")
        self.play("tschüss", "", "KIM")
        self.assertEqual(self.game.chapter.name, "whisper")

    def test_without_a_name_every_visit_is_fresh(self):
        self.game.start()
        self.play("schauen", "hallo 4", "tschüss", "", "hilfe")
        self.assertEqual(self.game.chapter.name, "welcome")

    def test_every_greeting_word_greets(self):
        self.to_greeting()
        self.play("hi 4", "HELLO1", "Hallo 3", "wesen2")
        self.assertEqual(self.game.chapter.name, "whisper")

    def test_a_greeting_is_not_a_name(self):
        self.game.start()
        self.play("Hallo", "hallo 4")
        self.assertEqual(self.pixel, ["red", "red"])
        self.play("Hilde")
        self.assertEqual(self.said[-1], t("welcome.intro").replace("{name}", "Hilde"))

    def test_keys_are_not_a_name(self):
        self.game.start()
        self.play("\x1b[3~\x1b[5~\x1b[[A")
        self.assertTrue(self.game.asked_name)
        self.play("\x1b[DKim")
        self.assertEqual(self.said[-1], t("welcome.intro").replace("{name}", "Kim"))

    def test_rustles_on_each_right_lamp(self):
        sounds = []
        self.game.sound = sounds.append
        self.to_greeting()
        self.play("licht 4", "licht 1", "licht 2")
        self.assertEqual(sounds, ["rascheln", "rascheln"])

    def test_new_name_flashes_and_a_solved_lamp_blinks(self):
        effects, sounds = [], []
        self.game.effect = effects.append
        self.game.sound = sounds.append
        self.game.start()
        self.play("Kim", "tschüss", "", "kim")
        self.assertEqual(effects, ["flash"])
        self.play("schauen", "hallo 4", "hallo 1", "hallo 3", "hallo 2", "hallo 1")
        self.assertEqual(effects, ["flash", "blink", "blink"])
        self.assertEqual(sounds[-1], "de_gold")

    def test_every_sound_has_its_file(self):
        sounds = []
        self.game.sound = sounds.append
        self.to_greeting()
        self.play("licht 4", "licht 1", "licht 3", "licht 2")
        for name in sounds:
            self.assertTrue((Path(__file__).parents[1] / "sounds" / f"{name}.wav").is_file())

    def test_full_welcome_until_a_name_is_known(self):
        self.game.start()
        self.play("tschüss", "")
        self.assertEqual(self.said[-1], self.first_welcome())

    def test_asks_for_the_name_once(self):
        self.game.start()
        self.play("", "Kim", "Kim")
        greeting = t("welcome.intro").replace("{name}", "Kim")
        self.assertEqual(self.said, [self.first_welcome(), greeting])
        self.assertEqual(self.pixel, ["green", "red"])

    def test_tag_is_not_taken_as_the_name(self):
        self.game.start()
        self.game.tag("04AABBCC")
        self.assertEqual(self.said[-1], t("tag_unknown"))
        self.play("Kim")
        self.assertEqual(self.said[-1], t("welcome.intro").replace("{name}", "Kim"))

    def test_each_known_tag_has_its_own_text(self):
        for uid in TAGS:
            self.game.tag(uid)
        self.assertEqual(self.said, [t(key) for key in TAGS.values()])
        self.assertEqual(len(set(self.said)), len(TAGS))

    def test_tag_wakes_the_station(self):
        self.game.start()
        self.play("tschüss")
        self.said.clear()
        self.game.tag("04AABBCC")
        self.assertEqual(self.said, [self.first_welcome(), t("tag_unknown")])
        self.assertTrue(self.game.used)

    def test_command_instead_of_name(self):
        self.game.start()
        self.play("hilfe")
        self.assertEqual(self.said[-1], t("help"))

    def test_long_name_fits_the_slip(self):
        self.game.start()
        self.play("\x1b" + "x" * 50)
        self.assertNotIn("\x1b", self.said[-1])
        self.assertIn("x" * NAME_LENGTH, self.said[-1])
        self.assertLessEqual(max(map(len, self.said[-1].splitlines())), LINE_LENGTH)

    def test_solve(self):
        self.to_greeting()
        self.play("licht 4", "LICHT 1", "licht3", "  licht  2 ")
        self.assertEqual(self.game.chapter.name, "whisper")
        self.assertEqual(self.lamps, {1: True, 2: True, 3: True, 4: True})

    def test_wrong_lamp_starts_over(self):
        self.to_greeting()
        self.play("licht 4", "licht 2")
        self.assertEqual(self.said[-1], t("greeting.scared"))
        self.assertFalse(any(self.lamps.values()))
        self.play("licht 4", "licht 1", "licht 3", "licht 2")
        self.assertEqual(self.game.chapter.name, "whisper")

    def test_bad_input_keeps_progress(self):
        self.to_greeting()
        self.play("licht 4", "licht", "licht 9", "licht 1 2", "xyz", "")
        self.assertEqual(self.game.chapter.greeted, 1)

    def test_help_belongs_to_the_chapter(self):
        self.play("hilfe", "schauen", "hilfe")
        self.assertEqual(
            self.said, [t("help"), t("greeting.look"), t("greeting.help")]
        )

    def test_looking_leads_from_the_welcome_to_the_lamps(self):
        self.play("hallo 4")
        self.assertEqual(self.pixel, ["red"])
        self.play("schauen", "hallo 4")
        self.assertTrue(self.lamps[4])

    def test_the_gold_solves_the_whisper(self):
        self.to_greeting()
        self.play("hallo 4", "hallo 1", "hallo 3", "hallo 2")
        self.assertEqual(self.said, [])  # the whisper is only heard
        self.game.tag("04AABBCC")
        self.assertEqual(self.game.chapter.name, "whisper")
        self.game.tag("6CECA204")
        self.assertEqual(self.said[-2:], [t("tag_gold"), t("pixels.intro")])
        self.assertEqual(self.game.chapter.name, "pixels")

    def skip_to(self, name):
        self.game.skip_to(name)
        return self.game.chapter

    def test_pixels_take_the_keys_in_any_order_and_grow(self):
        shown = []
        self.game.matrix = shown.append
        chapter = self.skip_to("pixels")
        self.play("los")
        self.assertEqual(len(chapter.keys), 2)
        lit = {cell for key in chapter.keys for cell in CELLS[key]}
        self.assertEqual(shown[-1][-1][1], lit)
        self.play("".join(reversed(chapter.keys)).replace(".", ","))
        self.assertEqual((self.pixel[-1], len(chapter.keys)), ("green", 3))
        keys = list(chapter.keys)
        self.play("".join(chapter.keys[1:]))  # one missing
        self.assertEqual((self.pixel[-1], chapter.keys), ("orange", keys))
        self.assertEqual(shown[-1][1:], chapter.frames())  # shown again
        self.play("xyz")
        self.assertEqual(self.pixel[-1], "red")
        while self.game.chapter is chapter:
            self.play("".join(chapter.keys))
        self.assertEqual(len(chapter.keys), chapter.last)
        self.assertEqual(self.game.chapter.name, "pixel_order")

    def test_the_first_pixel_rounds_are_shown_longer(self):
        chapter = self.skip_to("pixels")
        seconds = []
        for chapter.length in (2, 3, 4):
            chapter.next_pattern()
            seconds.append(round(chapter.frames()[0][0], 1))
        self.assertEqual(seconds, [4.8, 4.2, 3.6])

    def test_pixel_order_wants_the_same_order(self):
        chapter = self.skip_to("pixel_order")
        self.play("los")
        self.play("".join(reversed(chapter.keys)))
        self.assertEqual(self.pixel[-1], "orange")
        self.play(" ".join(chapter.keys))
        self.assertEqual(self.pixel[-1], "green")

    def test_the_deciphered_word(self):
        chapter = self.skip_to("cipher")
        self.play("schauen")
        self.assertIn("§§" + t("cipher.word") + "§§", self.said[-1])
        self.play("mond")
        self.assertIs(self.game.chapter, chapter)
        self.play("Mondblume")
        self.assertEqual(self.game.chapter.name, "dial")

    def test_the_dial_code(self):
        def turn(*turns):
            for steps in turns:
                for _ in range(abs(steps)):
                    self.game.turn(1 if steps > 0 else -1)
            self.game.push()

        self.skip_to("dial")
        turn(5, -3, 1)
        self.assertEqual(self.pixel[-1], "orange")
        turn(5, -3, 2)
        self.assertEqual(self.said[-1], t("dial.success"))
        self.assertIsNone(self.game.chapter)
        self.play("schauen", "hilfe")
        self.assertEqual(self.said[-2:], [t("all_done"), t("help")])

    def test_bye_forgets_the_visitor(self):
        self.game.start()
        self.play("Kim", "schauen", "hallo 4", "tschüss")
        self.assertEqual(self.said[-1], t("bye"))
        self.assertFalse(any(self.lamps.values()))
        self.play("")  # wakes the station
        self.assertEqual(self.said[-1], t("welcome0") + "\n" + t("who"))
        self.assertTrue(self.game.asked_name)
        self.assertIsNone(self.game.name)

    def test_used_only_after_typing(self):
        self.game.start()
        self.play("")
        self.assertFalse(self.game.used)
        self.play("Kim")
        self.assertTrue(self.game.used)
        self.play("tschüss")
        self.assertFalse(self.game.used)
        self.play("")  # wakes the station
        self.assertTrue(self.game.used)

    def test_lines_fit_the_slip(self):
        for lang, texts in TEXT.items():
            for key, text in texts.items():
                text = text.replace("{name}", "x" * NAME_LENGTH)
                for line in style.plain(text).splitlines():
                    self.assertLessEqual(len(line), LINE_LENGTH, f"{lang} {key}: {line}")

    def test_style_marks(self):
        self.assertEqual(style.plain("a **b //c//** d ** e"), "a b c d ** e")
        self.assertEqual(style.ansi("**b**"), "\x1b[1mb\x1b[22m")


if __name__ == "__main__":
    unittest.main()
