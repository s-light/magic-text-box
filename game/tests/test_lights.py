import tempfile
import unittest
from pathlib import Path

from hardware import lights


class LightsTest(unittest.TestCase):
    def test_lamp_fades_in_and_the_fifth_led_breathes(self):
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
            self.assertEqual(data[5:8], bytes((blue, green, red)))
            self.assertNotEqual(data[21:24], bytes(3))  # LED 5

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

    def test_breathes_dimly_while_nobody_is_there(self):
        strip = lights.Lights("unused")
        self.assertEqual(strip.heart.max_intensity, lights.HEART_IDLE[1])
        strip.visitor(True)
        self.assertEqual(strip.heart.max_intensity, lights.HEART_AWAKE[1])
        strip.visitor(False)
        self.assertEqual(strip.heart.min_intensity, lights.HEART_IDLE[0])

    def test_status_pixel_blinks_three_times_and_stays_dark(self):
        strip = lights.Lights("unused")
        strip.pixels.show = lambda: None
        strip.status("orange")
        seen = []
        for _ in range(100):
            strip.step()
            seen.append(tuple(strip.pixels[lights.STATUS_PIXEL]))
        changes = [c for before, c in zip([lights.DARK] + seen, seen) if c != before]
        self.assertEqual(changes, [lights.ORANGE, lights.DARK] * 3)

    def test_matrix_frames_run_and_end_dark(self):
        strip = lights.Lights("unused")
        strip.pixels.show = lambda: None
        strip.matrix([(lights.FRAME_SECONDS, {1})])
        strip.step()
        self.assertEqual(
            tuple(strip.pixels[lights.MATRIX_FIRST + 1]), lights.MATRIX_COLOR
        )
        strip.step()
        self.assertEqual(tuple(strip.pixels[lights.MATRIX_FIRST + 1]), lights.DARK)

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
