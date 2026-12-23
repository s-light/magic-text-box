import unittest

import style


class CutTest(unittest.TestCase):
    def test_terminal_shows_a_line_and_printer_gets_the_command(self):
        text = "**Tsch\u00fcss**\n!!CUT!!\n"
        self.assertIn(style.CUT_LINE, style.ansi(text))
        self.assertNotIn(style.CUT, style.plain(text))
        self.assertEqual(
            style.printer(text), b"Tschuess\n" + style.PRINTER_CUT + b"\n\n"
        )


if __name__ == "__main__":
    unittest.main()
