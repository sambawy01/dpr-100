import io
import unittest
import zipfile

import numpy as np
from music import build_dawproject_bytes

from .engine import SR, render, reopen, run, schedule, wave
from .report import test_tempo as compare_grid


class Engine(unittest.TestCase):
    def test_pickup(self):
        t = np.arange(0, 100) * 0.5 + 0.237
        events = {"beats": list(t), "downbeats": list(t[::4])}
        bpm, edits = schedule(events, 4)
        self.assertEqual(bpm, 120)
        self.assertEqual(edits[0]["start"], round(0.237 * SR))
        self.assertEqual(compare_grid(edits[0], t, 4), {"short_ms": 0, "long_ms": 0})

    def test_gap(self):
        t = np.arange(34) * 0.5
        t[12:] += 1
        self.assertEqual(schedule({"beats": t, "downbeats": [0]}, 4)[1], [])

    def test_no_anchors(self):
        r = run(
            build_dawproject_bytes,
            np.zeros((SR, 2), "f"),
            "test",
            {"beats": [], "downbeats": []},
            0,
        )
        self.assertEqual(r["loops"], [])
        self.assertIsNone(r["first_anchor"])

    def test_roundtrip(self):
        t = np.arange(30) * 0.25
        x = np.random.default_rng(2).normal(0, 0.05, (8 * SR, 2)).astype("f")
        r = run(
            build_dawproject_bytes,
            x,
            "test",
            {"beats": t, "downbeats": t[::3]},
            3,
            host=True,
        )
        self.assertEqual(r["loops"][0]["drift_ms"], 0)
        self.assertEqual(r["loops"][0]["end"], 6 * SR)

    def test_corruption(self):
        session = {"frames": SR, "meter": 4}
        media = {"A": wave(np.zeros((SR, 2), "f"))}
        archive = build_dawproject_bytes("A", 123, media, audit=session)
        with self.assertRaisesRegex(ValueError, "tempo"):
            list(reopen(archive, session, 125, media))
        bad = io.BytesIO()
        with (
            zipfile.ZipFile(io.BytesIO(archive)) as z,
            zipfile.ZipFile(bad, "w") as out,
        ):
            for name in z.namelist():
                out.writestr(
                    name, b"changed" if name.endswith(".wav") else z.read(name)
                )
        with self.assertRaisesRegex(ValueError, "media"):
            list(reopen(bad.getvalue(), session, 123, media))

    def test_external(self):
        from .session import compare

        x = np.zeros((512, 2), "f")
        self.assertTrue(compare(x, io.BytesIO(wave(x)))["equal"])
        y = x.copy()
        y[0, 0] = 0.5
        self.assertFalse(compare(x, io.BytesIO(wave(y)))["equal"])
        with self.assertRaisesRegex(ValueError, "format"):
            compare(x, io.BytesIO(wave(y[:-1])))

    def test_frame_boundaries(self):
        for n in (511, 512, 513, 44101):
            x = np.zeros((n, 2), "f")
            x[-1, 1] = 0.75
            np.testing.assert_array_equal(render(x), x)
