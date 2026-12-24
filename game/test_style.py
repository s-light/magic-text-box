import unittest

import style


class CutTest(unittest.TestCase):
    def test_terminal_shows_a_line_and_printer_gets_the_command(self):
        for mark, (line, command) in style.CUTS.items():
            text = f"**Tsch\u00fcss**\n{mark}\n"
            self.assertIn(line, style.ansi(text))
            self.assertNotIn(mark, style.plain(text))
            self.assertEqual(style.printer(text), 
                             style.PRINTER_SETUP + b"Tsch\x81ss\n" + command + b"\n\n")


if __name__ == "__main__":
    unittest.main()
