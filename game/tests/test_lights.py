import tempfile
import unittest
from pathlib import Path

from hardware import lights


class LightsTest(unittest.TestCase):
    def test_lamp_fades_in(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "spi"
            path.touch()
            strip = lights.Lights(str(path))
            strip.lamp(1, True)
            strip.step()
            first = strip.level[0]
            for _ in range(30):
                strip.step()
            self.assertTrue(0 < first < 1)
            self.assertEqual(strip.level, [1.0, 0.0, 0.0, 0.0])
            data = path.read_bytes()
            red, green, blue = lights.LAMP_COLOR
            start = 4 + 4 * lights.LAMPS.start + 1  # start frame, LEDs before
            self.assertEqual(data[start : start + 3], bytes((blue, green, red)))

    def test_areas_do_not_overlap_and_fit_on_the_strip(self):
        areas = (lights.LIVE_LEFT, lights.STATUS_AREA, lights.LIVE_RIGHT,
                 lights.MATRIX, lights.LAMPS)
        used = [i for area in areas for i in area.indices()]
        self.assertEqual(len(used), len(set(used)))
        self.assertLess(max(used), lights.PIXELS)

    def test_effect_ends_with_the_lamps_as_before(self):
        strip = lights.Lights("unused")
        strip.pixels.show = lambda: None
        strip.lamp(1, True)
        for _ in range(30):
            strip.step()
        for name in lights.EFFECTS:
            strip.effect(name)
            seen = []
            for _ in range(60):
                strip.step()
                seen.append(list(strip.level))
            self.assertNotEqual(min(seen), max(seen), name)
            self.assertEqual(strip.level, [1.0, 0.0, 0.0, 0.0], name)

    def test_plasma_moves_and_is_dim_while_nobody_is_there(self):
        strip = lights.Lights("unused")
        strip.pixels.show = lambda: None

        def live():
            strip.step()
            return [tuple(strip.pixels[i]) for i in lights.LIVE_LEFT.indices()]

        first = live()
        self.assertLess(max(map(max, first)), 20)
        strip.visitor(True)
        for _ in range(60):
            awake = live()
        self.assertGreater(max(map(max, awake)), 40)
        self.assertNotEqual(awake, live())
        for i in range(lights.LIVE_LEFT.start):
            self.assertEqual(tuple(strip.pixels[i]), lights.DARK)

    def test_comets_run_from_the_center_outward_and_end_dark(self):
        strip = lights.Lights("unused")
        strip.pixels.show = lambda: None
        strip.status("green")
        seen = []
        for _ in range(100):
            strip.step()
            seen.append([tuple(strip.pixels[i]) for i in lights.STATUS_AREA.indices()])
        for frame in seen:
            self.assertEqual(frame, frame[::-1])
        lit = [[i for i, c in enumerate(frame) if c != lights.DARK] for frame in seen]
        self.assertEqual(lit[0], [9, 10])
        self.assertIn(19, sum(lit, []))
        self.assertEqual(lit[-1], [])

    def test_matrix_frames_run_and_end_dark(self):
        strip = lights.Lights("unused")
        strip.pixels.show = lambda: None
        strip.matrix([(lights.FRAME_SECONDS, {1})])
        strip.step()
        self.assertEqual(
            tuple(strip.pixels[lights.MATRIX.start + 1]), lights.MATRIX_COLOR
        )
        strip.step()
        self.assertEqual(tuple(strip.pixels[lights.MATRIX.start + 1]), lights.DARK)

    def test_off_leaves_every_led_dark(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "spi"
            path.touch()
            strip = lights.Lights(str(path))
            strip.lamp(1, True)
            strip.start()
            strip.off()
            colors = path.read_bytes()[4 : 4 + 4 * lights.PIXELS]
            self.assertEqual([colors[i + 1 : i + 4] for i in range(0, len(colors), 4)],
                             [bytes(3)] * lights.PIXELS)


if __name__ == "__main__":
    unittest.main()
