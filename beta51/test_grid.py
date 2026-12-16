import unittest

import numpy as np

from beta5.engine import SR

from .grid import opening, propose, tempo


class Check(unittest.TestCase):
    def test_missing(self):
        self.assertEqual(tempo([], 4), (120, "unset"))
        self.assertIsNone(opening([], [], 0, []))

    def test_recovery(self):
        t = np.arange(1, 65) * 0.5
        a = t[3::4]
        x = np.ones((2 * SR, 2), "f")
        self.assertEqual(opening(t, a, 4, x), 0.0)
        self.assertIsNone(opening(t + 0.2, a + 0.2, 4, x))
        self.assertIsNone(opening(t, a, 4, x * 0))
        self.assertIsNone(opening(t, t[1::4], 4, x))

    def test_tempo(self):
        self.assertEqual(tempo(np.arange(100) * 0.5, 4), (120, "long"))
        self.assertEqual(tempo(np.arange(25) * 0.5, 4), (120, "short"))
        self.assertEqual(tempo(np.cumsum(np.linspace(0.4, 0.6, 150)), 4)[1], "variable")

    def test_half_time(self):
        t = np.arange(160) * 0.25
        g = propose(
            {"beats": t, "downbeats": []},
            0,
            {"down": t[::8], "times": t[::2]},
            {"dp": t[::2], "multi": t[::2]},
            np.zeros((SR, 2)),
        )
        self.assertEqual(g["meter"], 4)
        self.assertEqual(g["bpm"], 120)

    def test_double_time(self):
        t = np.arange(160) * 0.3
        g = propose(
            {"beats": t[::2], "downbeats": []},
            0,
            {"down": t[::4], "times": t},
            {"dp": t, "multi": t},
            np.zeros((SR, 2)),
        )
        self.assertEqual(g["bpm"], 200)
        self.assertEqual(g["meter"], 4)

    def test_no_votes(self):
        t = np.arange(120) * 0.5
        g = propose(
            {"beats": t, "downbeats": []},
            0,
            {"down": [], "times": t},
            {"dp": t, "multi": t},
            np.zeros((SR, 2)),
        )
        self.assertEqual(g["choice"], "unknown")
