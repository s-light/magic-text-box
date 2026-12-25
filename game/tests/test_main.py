import unittest
from unittest import mock

import main
import style


class SimulationTest(unittest.TestCase):
    def test_typed_lines_can_stand_in_for_the_hardware(self):
        self.assertEqual(main.simulated(":-3"), ("turn", -3))
        self.assertEqual(main.simulated(":push"), ("push", None))
        self.assertEqual(main.simulated(":6ceca204"), ("tag", "6CECA204"))
        self.assertIsNone(main.simulated("hallo 3"))

    def test_what_one_input_says_is_one_slip(self):
        with mock.patch.object(main, "show"), \
                mock.patch.object(main.printer, "slip") as slip:
            main.say("eins")
            main.say("zwei")
            main.print_page()
            main.print_page()  # nothing new: no empty slip
        slip.assert_called_once_with(style.printer("eins\nzwei"))

    def test_the_matrix_is_drawn_over_itself_and_ends_dark(self):
        with mock.patch.object(main, "show") as show, \
                mock.patch.object(main.time, "sleep"):
            main.matrix([(1, {0, 19})])
            main.draw_matrix()
            main.draw_matrix()  # once only
        dark = ". . . .\n" * 4 + ". . . ."
        lit, after = [c.args[0] for c in show.call_args_list]
        self.assertEqual(lit, "* . . .\n" + ". . . .\n" * 3 + ". . . *")
        self.assertEqual(after, "\x1b[5A" + dark)


if __name__ == "__main__":
    unittest.main()
