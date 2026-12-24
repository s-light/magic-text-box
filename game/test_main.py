import os
import tempfile
import unittest
from unittest import mock

import main
import style


class PrintTest(unittest.TestCase):
    def test_slips_reach_the_printer_completely_and_in_order(self):
        with tempfile.NamedTemporaryFile() as printer:
            with mock.patch.dict(os.environ, MTB_PRINTER=printer.name), \
                    mock.patch.object(main, "show"):
                main.say("eins")
                main.say("zwei")
                main.slips.put(None)
                main.print_slips()
            self.assertEqual(
                printer.read(), style.printer("eins") + style.printer("zwei")
            )

    def test_printing_can_be_switched_off(self):
        with tempfile.NamedTemporaryFile() as off:
            with mock.patch.dict(os.environ, MTB_PRINTER="/nonexistent"), \
                    mock.patch.object(main, "NO_PRINT", off.name), \
                    mock.patch.object(main, "show"):
                main.say("eins")
        self.assertTrue(main.slips.empty())

    def test_typed_lines_can_stand_in_for_the_hardware(self):
        self.assertEqual(main.simulated(":-3"), ("turn", -3))
        self.assertEqual(main.simulated(":push"), ("push", None))
        self.assertEqual(main.simulated(":6ceca204"), ("tag", "6CECA204"))
        self.assertIsNone(main.simulated("hallo 3"))


if __name__ == "__main__":
    unittest.main()
