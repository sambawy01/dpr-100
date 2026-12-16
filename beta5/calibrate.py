"""Known-answer source renders. Keep labels out of the music panel."""

import json
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

from .engine import SR, bounce, render, reopen, require, sha


def check(folder, writer, example):
    truth = json.loads((folder / "truth.json").read_text())
    parts = {
        v: (folder / (v + ".wav")).read_bytes()
        for v in ("kick", "snare", "hat", "bass", "keys", "pluck")
    }
    require(
        all(sha(d) == truth["sha256"][k + ".wav"] for k, d in parts.items()), "source"
    )
    require(sha((folder / "mix.wav").read_bytes()) == truth["sha256"]["mix.wav"], "mix")
    sr, ref = wavfile.read(folder / "mix.wav")
    require(sr == SR, "rate")
    stop = truth["downbeats"][8]
    bpm = int(folder.name.split("-")[1])
    edit = {"start": 0, "end": stop, "grid_frames": round(32 * 60 / bpm * SR)}
    session = {
        "rate": sr,
        "frames": len(ref),
        "meter": 4,
        "loops": [edit],
        "origin": "synthetic",
    }
    project = writer("DPR calibration", bpm, parts, audit=session)
    if folder.name == "straight-120-16":
        example.write_bytes(project)
    dry = np.zeros_like(ref)
    changed = np.zeros_like(ref)
    for role, x in zip(parts, reopen(project, session, bpm, parts), strict=True):
        y = render(x)
        require(np.array_equal(y, x), "bus")
        dry += y
        if role == "bass":
            old = y[:stop].copy()
            y[:stop] *= 10 ** (-3 / 20)
            gain = 20 * np.log10(np.linalg.norm(y[:stop]) / np.linalg.norm(old))
        changed += y
    require(np.array_equal(dry, ref), "null")
    require(
        np.array_equal(changed[stop:], ref[stop:]) and abs(gain + 3) < 1e-4, "isolation"
    )
    return {
        "case": folder.name,
        "bass_db": float(gain),
        "null_max": float(abs(dry - ref).max()),
        "loop": bounce(dry, edit, True),
    }


if __name__ == "__main__":
    root, forge, out = map(Path, sys.argv[1:])
    sys.path.insert(0, str(forge.resolve()))
    from music import build_dawproject_bytes

    out.mkdir(exist_ok=False)
    records = []
    for key in json.loads(Path("groundtruth/results/inventory.json").read_text()):
        records.append(
            check(root / key, build_dawproject_bytes, out / "example.dawproject")
        )
        print(key, flush=True)
    (out / "calibration.json").write_text(json.dumps(records, indent=2))
