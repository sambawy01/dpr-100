"""Verify saved evidence against regenerated source labels and MIDI."""

import csv
import json
import sys
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.io import wavfile

from beta3.ensemble import f1

from .run import STEP, SUITE
from .source import SR, VOICES, design, digest, verify_midi


def audit(root):
    def read(name, count):
        with (root / (name + ".csv")).open() as f:
            rows = list(csv.DictReader(f))
        if len(rows) != count:
            raise ValueError(name)
        return rows

    grid = read("grid", 26)
    inventory = {}
    for style, bpm, bars in SUITE:
        key = f"{style}-{bpm}-{bars}"
        folder = root / key
        truth = json.loads((folder / "truth.json").read_text())
        plan, chords = design(style, bpm, bars)
        if (
            json.loads((folder / "plan.json").read_text()) != plan
            or truth["chord_midi_by_bar"] != chords
        ):
            raise ValueError(key)
        verify_midi(folder / "notes.mid", plan)
        for name, sha in truth["sha256"].items():
            if digest(folder / name) != sha:
                raise ValueError(name)
        beats = np.rint(np.arange(4 * bars) * round(60e6 / bpm) * SR / 1e6).astype(int)
        np.testing.assert_array_equal(beats, truth["beats"])
        np.testing.assert_array_equal(beats[::4], truth["downbeats"])
        mix = wavfile.read(folder / "mix.wav")[1]
        np.testing.assert_array_equal(
            mix, sum(wavfile.read(folder / (v + ".wav"))[1] for v in VOICES)
        )
        by_step = {int(r["insert_samples"]): r for r in grid if r["case"] == key}
        for step, name in [(0, "mix"), (STEP, "splice")]:
            r = by_step[step]
            mid = beats[len(beats) // 2]
            ref = (beats + (beats >= mid) * step) / SR
            path = folder / (name + ".wav")
            if digest(path) != r["sha256"] or int(r["insert_at"]) != mid:
                raise ValueError(key)
            if step:
                np.testing.assert_array_equal(
                    wavfile.read(path)[1],
                    np.vstack([mix[:mid], np.zeros((step, 2), "f"), mix[mid:]]),
                )
            for col, metric, labels in [
                ("observed", "beat_f1", ref),
                ("anchors", "bar_f1", ref[::4]),
            ]:
                if f1(json.loads(r[col]), labels, 0.07) != float(r[metric]):
                    raise ValueError(metric)
        inventory[key] = {
            "sha256": truth["sha256"],
            "notes": len(truth["notes"]),
            "samples": len(mix),
            "midi_unchanged": json.loads((folder / "unchanged.json").read_text()),
        }
    for step in (0, STEP):
        rows = [r for r in grid if int(r["insert_samples"]) == step]
        scores = [float(r["timing"]) for r in rows if r["timing"]]
        print(
            step,
            len(scores),
            mean(scores),
            mean(float(r["beat_f1"]) for r in rows),
            mean(float(r["bar_f1"]) for r in rows),
        )
    for name, n in [("cuts", 65), ("challenge", 130), ("comparison", 130)]:
        rows = read(name, n)
        prefix = "baseline_" if name == "comparison" else ""
        print(
            name,
            sum(int(r[prefix + "hit"]) for r in rows),
            sum(int(r[prefix + "extra"]) for r in rows if not r["channel"]),
        )
    read("stereo", 39)
    read("tones", 18)
    read("digital", 65)
    (root / "inventory.json").write_text(json.dumps(inventory, indent=2) + "\n")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
