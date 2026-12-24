import unittest

import main


class SimulationTest(unittest.TestCase):
    def test_typed_lines_can_stand_in_for_the_hardware(self):
        self.assertEqual(main.simulated(":-3"), ("turn", -3))
        self.assertEqual(main.simulated(":push"), ("push", None))
        self.assertEqual(main.simulated(":6ceca204"), ("tag", "6CECA204"))
        self.assertIsNone(main.simulated("hallo 3"))


if __name__ == "__main__":
    unittest.main()
