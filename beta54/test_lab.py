import unittest
import numpy as np
from .boundary import classify, LIMIT, seam
from .pulse import propose
from .policy import consensus, combine
from .panel import validate


class Lab(unittest.TestCase):
    def test_clean_step(self):
        x = np.repeat(
            (0.2 * np.sin(np.arange(10000) * 0.1))[:, None], 2, axis=1
        ).astype("f")
        a, b = x[:5000], x[5000:]
        self.assertLess(classify(a, b), LIMIT)
        r = seam("step", a, b + 0.03)
        self.assertGreater(r["before"], r["limit"])
        self.assertLessEqual(r["after"], r["limit"])

    def test_noise_floor(self):
        z = np.zeros((4410, 2), "f")
        self.assertEqual(classify(z, z), 0)
        self.assertLess(classify(z, z + 0.0001), LIMIT)

    def test_phase_guard(self):
        m = dict(
            old={"adaptive": 16},
            gpu={"adaptive": 7},
            new={"adaptive": 16},
            gpu_f1=0.98,
            beat_f1=0.98,
        )
        self.assertEqual(consensus(m, True), ("clock_review", None))
        m["gpu"]["adaptive"] = 16.5
        self.assertEqual(consensus(m, True), ("median", 16))
        m["beat_f1"] = 0.6
        self.assertEqual(consensus(m, True), ("phase_review", None))
        self.assertEqual(consensus(m, False), ("carry", None))

    def test_repair(self):
        a = combine(83, {}, None, False, 0)
        b = combine(83, {}, None, False, 6)
        self.assertEqual(a["core54"], b["core54"])
        self.assertGreater(a["beta54"], b["beta54"])

    def test_silence(self):
        self.assertEqual(
            propose(np.zeros(5000), [[], []], [[], []])["decision"], "abstain"
        )

    def test_ratings(self):
        with self.assertRaises(ValueError):
            validate([], [])
        a = [
            dict(
                sha=i,
                seat=s,
                repeat=0,
                recognized=0,
                unfinished=int(i == 20),
                repair=15 * i,
            )
            for s in ["Ali", "Producer"]
            for i in range(21)
        ]
        t = [dict(sha=i, cuts=i % 7, beta53=95 - i, beta54=92 - i) for i in range(21)]
        v = validate(a, t)
        self.assertEqual(len(v), 12)
        self.assertAlmostEqual(v[2]["rho"], -1)
        self.assertEqual(v[2]["unfinished"], 1)
