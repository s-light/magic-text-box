import os
import tempfile
import unittest
from unittest import mock

from hardware import printer


class PrinterTest(unittest.TestCase):
    def test_slips_reach_the_printer_completely_and_in_order(self):
        with tempfile.NamedTemporaryFile() as device:
            with mock.patch.dict(os.environ, MTB_PRINTER=device.name), \
                    mock.patch.object(printer, "NO_PRINT", "/nonexistent"):
                printer.start()
                printer.slip(b"eins")
                printer.slip(b"zwei")
                printer.stop()
            self.assertEqual(device.read(), b"einszwei")

    def test_printing_can_be_switched_off(self):
        with tempfile.NamedTemporaryFile() as off:
            with mock.patch.dict(os.environ, MTB_PRINTER="/nonexistent"), \
                    mock.patch.object(printer, "NO_PRINT", off.name):
                printer.slip(b"eins")
        self.assertTrue(printer.slips.empty())


if __name__ == "__main__":
    unittest.main()
