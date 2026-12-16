"""Score both detectors on identical full-length mixes and novel cut positions."""

import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from scipy.io import wavfile

from .run import cut_eval, save
from .source import SR


def test_cut(args):
    root, r = args
    rate, x = wavfile.read(root / r["case"] / "mix.wav")
    if rate != SR:
        raise ValueError("sample rate")
    ch = r["channel"]
    if ch:
        i, w = int(r["sample"]), int(r["width"])
        x[i : i + w, {"L": 0, "R": 1, "both": slice(None)}[ch]] = 0
        result = cut_eval(x, i, ch, w)
    else:
        result = cut_eval(x)
    return dict(
        **r,
        baseline_hit=result["hit"],
        baseline_extra=result["extra"],
        baseline_events=result["detections"],
    )


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    with (folder / "challenge.csv").open() as f:
        rows = list(csv.DictReader(f))
    with ProcessPoolExecutor(3) as pool:
        save(
            folder / "comparison.csv",
            list(pool.map(test_cut, [(folder, r) for r in rows])),
        )
