import unittest

import style


class CutTest(unittest.TestCase):
    def test_terminal_shows_a_line_and_printer_gets_the_command(self):
        for mark, (line, command) in style.CUTS.items():
            text = f"**Tsch\u00fcss**\n{mark}\n"
            self.assertIn(line, style.ansi(text))
            self.assertNotIn(mark, style.plain(text))
            self.assertEqual(style.printer(text), 
                             style.PRINTER_SETUP
                             + b"\x1bE\x01Tsch\x81ss\x1bE\x00\n" + command)


class PrinterStyleTest(unittest.TestCase):
    def test_every_mark_becomes_its_commands(self):
        for mark, (on, off) in style.ESCPOS.items():
            self.assertEqual(style.printer(f"a {mark}b{mark} c"),
                             style.PRINTER_SETUP + b"a " + on + b"b" + off + b" c\n" + style.FEED)

    def test_styles_inside_styles(self):
        bold, tall = style.ESCPOS["**"], style.ESCPOS["^^"]
        self.assertEqual(style.printer("**^^a^^**"),
                         style.PRINTER_SETUP + bold[0] + tall[0] + b"a"
                         + tall[1] + bold[1] + b"\n" + style.FEED)

    def test_an_answer_is_fed_into_view_unless_it_ends_with_a_cut(self):
        self.assertTrue(style.printer("eins\n").endswith(b"eins\n\n" + style.FEED))
        self.assertNotIn(style.FEED, style.printer("eins\n!!CUT!!\n"))


if __name__ == "__main__":
    unittest.main()
