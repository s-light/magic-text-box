import unittest

from hardware.rfid import LOST_POLLS, TagTracker


class TagTrackerTest(unittest.TestCase):
    def test_reports_a_tag_once_until_it_is_taken_away(self):
        tracker = TagTracker()
        self.assertEqual(tracker.update("AA"), "AA")
        # one missed poll does not count as taken away
        self.assertEqual([tracker.update(u) for u in ("AA", None, "AA")], [None] * 3)
        for _ in range(LOST_POLLS):
            tracker.update(None)
        self.assertEqual(tracker.update("AA"), "AA")
        self.assertEqual(tracker.update("BB"), "BB")


if __name__ == "__main__":
    unittest.main()
