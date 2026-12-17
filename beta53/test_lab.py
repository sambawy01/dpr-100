import unittest
import numpy as np
from .full import seam, SR
from .tasks import warp, compressor, snap
from .report import inspect, score, TASKS


class Lab(unittest.TestCase):
    def setUp(self):
        self.x = np.repeat(
            (0.5 * np.sin(2 * np.pi * 440 * np.arange(SR * 2) / SR)).astype("f")[
                :, None
            ],
            2,
            axis=1,
        )

    def test_boundary(self):
        r = seam("clean", self.x, self.x)
        self.assertNotIn("action", r)
        r = seam("step", self.x, self.x + 0.5)
        self.assertGreater(r["before"], 1)
        self.assertEqual(r["after"], 0)

    def test_silence(self):
        x = self.x * 0
        self.assertEqual(seam("silence", x, x)["before"], 0)

    def test_grid(self):
        d = dict(proposal=dict(grid=dict(beats=[])), bpm=120)
        self.assertEqual(snap(self.x, 0, d)["status"], "no_grid")
        d["proposal"]["grid"]["beats"] = [0, 0.5, 1.09, 1.5]
        r = snap(self.x, 0, d)
        self.assertAlmostEqual(r["before"], 90, places=1)
        self.assertEqual(r["after"], 0)

    def test_warp(self):
        for tempo, semi in [(0.9, 0), (1.1, 0), (1, 2), (1, -2)]:
            y = warp(self.x, tempo, 2 ** (semi / 12))
            self.assertLess(abs(len(y) - len(self.x) / tempo), SR * 0.03)
            hz = np.argmax(abs(np.fft.rfft(y[:, 0]))) * SR / len(y)
            self.assertLess(abs(hz - 440 * 2 ** (semi / 12)), 2)

    def test_compressor(self):
        a = compressor(self.x, 2)
        b = compressor(self.x, 6)
        self.assertLess(np.linalg.norm(b), np.linalg.norm(a))

    def test_cost(self):
        self.assertEqual(len(set(TASKS)), 29)
        self.assertGreater(score(80, 2), score(80, 3))
        self.assertEqual(score(80, 7, 0), 80)
        with self.assertRaises(ValueError):
            inspect([], None)
