import os
import tempfile
import unittest

import storage


class StorageTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, "progress.json")

    def test_save_and_load(self):
        storage.save(self.path, {"names": ["jörg"], "solved_by": ["jörg"]})
        self.assertEqual(
            storage.load(self.path), {"names": ["jörg"], "solved_by": ["jörg"]}
        )

    def test_missing_or_broken_file_starts_fresh(self):
        self.assertEqual(storage.load(self.path), {})
        for content in ("{half", "[]", '{"names": 5}'):
            with open(self.path, "w") as file:
                file.write(content)
            self.assertEqual(storage.load(self.path), {}, content)

    def test_missing_stick_does_not_stop_the_game(self):
        storage.save("/nonexistent/progress.json", {"names": []})

    def test_stick_that_turns_up_later(self):
        folder = os.path.join(os.path.dirname(self.path), "stick")
        stick = storage.Stick(os.path.join(folder, "progress.json"))
        restored = []
        stick.poll(restored.append)
        stick.save({"names": []})  # no stick yet: nothing happens
        os.mkdir(folder)
        stick.poll(restored.append)
        stick.poll(restored.append)
        self.assertEqual(restored, [{}])
        stick.save({"names": ["kim"]})
        self.assertEqual(storage.load(stick.path)["names"], ["kim"])


if __name__ == "__main__":
    unittest.main()
