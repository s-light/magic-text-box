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


if __name__ == "__main__":
    unittest.main()
