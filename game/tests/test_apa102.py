import unittest

from hardware import apa102


class FrameTest(unittest.TestCase):
    def test_one_led_on_one_off(self):
        data = apa102.frame([(1, 2, 3), (0, 0, 0)])
        light = 0xE0 | apa102.BRIGHTNESS
        self.assertEqual(data[:4], bytes(4))
        self.assertEqual(data[4:12], bytes((light, 3, 2, 1, light, 0, 0, 0)))
        self.assertEqual(data[12:], bytes(4))


if __name__ == "__main__":
    unittest.main()
