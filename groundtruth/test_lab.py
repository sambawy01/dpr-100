import json
import os
import tempfile
import unittest
from pathlib import Path

import mido
import numpy as np

from .digital import isolated, locate
from .run import SUITE, cut_eval, tones
from .source import SR, check, design, digest, render, verify_midi


class Lab(unittest.TestCase):
    def test_intent_boundary(self):
        x = np.full((6 * SR, 2), 0.15, "f")
        for i in range(1, 5):
            x[SR * i : SR * i + 441] = 0
        self.assertEqual(len(locate(x)), 4)
        self.assertEqual(isolated(locate(x)), [])
        x[SR // 2 : SR // 2 + 882] = 0
        self.assertEqual(isolated(locate(x)), [(SR // 2, 882, "both")])

    def test_matched_controls(self):
        self.assertEqual(len(set(SUITE)), 13)
        ref, chords = design("straight", 120, 16)
        static, held = design("static", 120, 16)
        self.assertEqual(ref["edits"][1:4], static["edits"][1:4])
        self.assertEqual(len(set(map(tuple, held))), 1)
        self.assertEqual(len(set(map(tuple, chords))), 4)

    def test_localization(self):
        x = np.full((2 * SR, 2), 0.1, "f")
        x[SR : SR + 882, 0] = 0
        self.assertEqual(cut_eval(x, SR, "L", 882)["hit"], 1)
        self.assertEqual(cut_eval(x, SR, "R", 882)["hit"], 0)
        self.assertEqual(cut_eval(x, SR + SR // 10, "L", 882)["hit"], 0)

    def test_tones_keep_missing(self):
        rows = list(tones())
        self.assertEqual(len(rows), 18)
        for r in rows:
            self.assertEqual(r["harmony"] is None, r["windows"] == 0)

    def test_bridge(self):
        root = Path(os.environ["TEMPU_ROOT"])
        check(root)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            mix, t = render(folder, root, "swing", 90, 4)
            self.assertEqual(t["beats"], list(range(0, len(mix), 29400)))
            self.assertEqual(t["downbeats"], t["beats"][::4])
            for name, sha in t["sha256"].items():
                self.assertEqual(digest(folder / name), sha)
            self.assertEqual(
                json.loads((folder / "unchanged.json").read_text()),
                {
                    "mute": True,
                    "solo": True,
                    "reverse": True,
                    "gain": True,
                    "volume": True,
                    "clips": True,
                    "rate": False,
                },
            )
            file = folder / "notes.mid"
            midi = mido.MidiFile(file)
            next(m for m in midi.tracks[1] if m.type == "note_on").note += 1
            midi.save(file)
            with self.assertRaisesRegex(ValueError, "note mismatch"):
                verify_midi(file, json.loads((folder / "plan.json").read_text()))
