import unittest

from apa102 import BRIGHTNESS, COLOR, frame


class FrameTest(unittest.TestCase):
    def test_one_led_on_and_one_off(self):
        red, green, blue = COLOR
        head = 0xE0 | BRIGHTNESS
        self.assertEqual(
            frame([True, False]),
            bytes([0, 0, 0, 0, head, blue, green, red, head, 0, 0, 0, 0, 0, 0, 0]),
        )


if __name__ == "__main__":
    unittest.main()
