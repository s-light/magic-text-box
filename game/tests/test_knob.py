import unittest

from hardware.knob import Quadrature

ONE_WAY = [(0, 1), (1, 1), (1, 0), (0, 0)]


class QuadratureTest(unittest.TestCase):
    def turn(self, levels):
        decoder = Quadrature(0, 0)
        return [step for step in (decoder.update(a, b) for a, b in levels) if step]

    def test_one_step_per_detent_in_both_directions(self):
        self.assertEqual(self.turn(ONE_WAY * 2), [1, 1])
        back = ONE_WAY[-2::-1] + [(0, 0)]
        self.assertEqual(self.turn(back), [-1])

    def test_bounce_counts_nothing(self):
        self.assertEqual(self.turn([(0, 1), (0, 0)] * 5), [])


if __name__ == "__main__":
    unittest.main()
