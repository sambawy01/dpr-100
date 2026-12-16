"""Boundary challenge using the original archived estimates and audio."""

import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

from beta2.replay import verify
from beta5.engine import SR, require
from beta5.report import write

from .grid import opening


def replay(root, out):
    rows = []
    with open("groundtruth/results/grid.csv") as f:
        for r in csv.DictReader(f):
            if int(r["insert_samples"]):
                continue
            path = root / r["case"] / "mix.wav"
            verify(path, r["sha256"])
            sr, x = wavfile.read(path, mmap=True)
            require(sr == SR, "rate")
            t = np.array(json.loads(r["observed"]))
            a = np.array(json.loads(r["anchors"]))
            for name, offset in [("original", 0), ("silence", 0.2), ("pickup", 0.125)]:
                prefix = np.zeros((int(offset * sr), 2), "f")
                if name == "pickup":
                    prefix[:800] = x[:800]
                y = np.concatenate([prefix, x[: 2 * sr]])
                decision = opening(t + offset, a + offset, 4 if len(a) else 0, y)
                rows.append(
                    {
                        "case": r["case"],
                        "condition": name,
                        "anchored": int(len(a) > 0),
                        "added": int(decision is not None),
                    }
                )
    write(out, rows)


if __name__ == "__main__":
    replay(*map(Path, sys.argv[1:]))
