import tempfile
import unittest
from pathlib import Path

import numpy as np

from cue_mix import RATE, automate, cue, finish, read, track


class CueTest(unittest.TestCase):
    def test_transient_survives_trim_and_speed(self):
        source, bus = track(1), track(2)
        source[RATE // 2] = .7
        cue(bus, source, .75, trim=(.25, .85), hit=.5, rate=.5, pan=1)
        self.assertEqual(bus[:, 1].argmax(), round(.75 * RATE))
        self.assertFalse(bus[:, 0].any())
        self.assertEqual(np.count_nonzero(source), 2)

    def test_boundaries_and_automation(self):
        source, bus = track(1), track(.5)
        source[:] = .5
        cue(bus, source, .1, hit=.5, pan=[(0, -1), (.25, 0), (.49, 1)])
        self.assertEqual(bus[0, 1], 0)
        self.assertEqual(bus[-1, 0], 0)
        automate(bus, [(0, 0), (.25, -20)])
        np.testing.assert_allclose(bus[RATE // 4], [.05, .05])
        with self.assertRaises(ValueError):
            cue(bus, source, .3, hit=.19, trim=(.2, .6))

    def test_export(self):
        air = track(1)
        air[:] = .1 * np.sin(np.arange(RATE)[:, None] * 2 * np.pi * 330 / RATE)
        tap = track(1)
        tap[RATE // 2] = 1.5
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "pass"
            with self.assertRaises(ValueError):
                finish({"air": air, "tap": tap[:-1]}, out)
            data = {"air": air, "tap": tap}
            master = read(finish(data, out, target=-17))
            self.assertLess(abs(master).max(), .83)
            np.testing.assert_allclose(master, read(out / "air.wav") + read(out / "tap.wav"), atol=4e-7)
            with self.assertRaises(FileExistsError):
                finish(data, out)


if __name__ == "__main__":
    unittest.main()
