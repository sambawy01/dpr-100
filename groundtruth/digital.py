"""Diagnostic only. Exact-zero runs cannot determine musical intent."""

import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

from .run import save
from .source import SR, digest


def locate(x):
    masks = x == 0
    events = []
    for label, mask in zip(
        ("L", "R", "both"), (masks[:, 0], masks[:, 1], masks.all(axis=1)), strict=True
    ):
        edges = np.diff(np.r_[0, mask.astype(np.int8), 0])
        for i, j in zip(
            np.flatnonzero(edges == 1), np.flatnonzero(edges == -1), strict=True
        ):
            if not 0.004 * SR <= j - i <= 0.1 * SR or i < 441 or j + 441 > len(x):
                continue
            if label != "both" and masks[i:j, int(label == "L")].mean() > 0.5:
                continue
            margins = np.stack([x[i - 441 : i], x[j : j + 441]])
            active = np.mean(margins**2, axis=1) > 1e-9
            if active.all() if label == "both" else active[:, int(label == "R")].all():
                events.append((int(i), int(j - i), label))
    return sorted(events)


def evaluate(root):
    with (root / "cuts.csv").open() as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        folder = root / row["case"]
        path = folder / "mix.wav"
        if (
            digest(path)
            != json.loads((folder / "truth.json").read_text())["sha256"]["mix.wav"]
        ):
            raise ValueError("fixture mismatch")
        rate, x = wavfile.read(path)
        if rate != SR:
            raise ValueError("sample rate")
        ch = row["channel"]
        if ch:
            i, w = int(row["sample"]), int(row["width_samples"])
            x[i : i + w, {"L": 0, "R": 1, "both": slice(None)}[ch]] = 0
        events = locate(x)
        yield {
            "case": row["case"],
            "channel": ch,
            "width": row["width_samples"],
            "baseline": row["hit"],
            "exact": int(bool(ch) and (i, w, ch) in events),
            "count": len(events),
            "events": json.dumps(events),
        }


def isolated(events):
    """Ignore four or more equally spaced silences, allowing 2 ms of drift."""
    recurring = set()
    for k, (i, w, ch) in enumerate(events):
        for j, d, c in events[k + 1 :]:
            if c != ch or abs(d - w) > 88 or j - i < SR // 8:
                continue
            group = [i, j]
            for m in (2, 3):
                match = next(
                    (
                        t
                        for t, u, v in events
                        if v == ch
                        and abs(u - w) <= 88
                        and abs(t - i - m * (j - i)) <= 88
                    ),
                    None,
                )
                if match is None:
                    break
                group.append(match)
            if len(group) == 4:
                recurring.update((t, ch) for t in group)
    return [(t, w, c) for t, w, c in events if (t, c) not in recurring]


def challenge(folder):
    rng = np.random.default_rng(8751)
    for path in sorted(folder.glob("*/mix.wav")):
        rate, x = wavfile.read(path)
        if rate != SR:
            raise ValueError("sample rate")
        base = isolated(locate(x))
        yield {
            "case": path.parent.name,
            "channel": "",
            "sample": "",
            "width": "",
            "hit": 0,
            "extra": len(base),
        }
        for ch in ("L", "R", "both"):
            for w in (353, 662, 1323):
                i = int(rng.integers(SR, len(x) - SR - w))
                y = x.copy()
                y[i : i + w, {"L": 0, "R": 1, "both": slice(None)}[ch]] = 0
                found = isolated(locate(y))
                hit = int((i, w, ch) in found)
                yield {
                    "case": path.parent.name,
                    "channel": ch,
                    "sample": i,
                    "width": w,
                    "hit": hit,
                    "extra": len(found) - hit,
                }


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    save(folder / "digital.csv", list(evaluate(folder)))
    save(folder / "challenge.csv", list(challenge(folder)))
