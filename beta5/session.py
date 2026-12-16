"""Export one private Forge project and verify a dry return from another host."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

from beta2.replay import jobs, verify

from .engine import SR, require, run, sha
from .run import panel


def compare(x, path):
    y, sr = sf.read(path, dtype="float32", always_2d=True)
    require(sr == SR and y.shape == x.shape and np.isfinite(y).all(), "return format")
    diff = y.astype("d") - x
    return {
        "equal": bool(np.array_equal(x, y)),
        "peak_error": float(np.abs(diff).max()),
        "rms_error": float(np.sqrt(np.mean(diff**2))),
        "pcm_sha": sha(y),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("forge", type=Path)
    p.add_argument("sha")
    p.add_argument("project", type=Path)
    p.add_argument("--bounce", type=Path)
    a = p.parse_args()
    require(
        a.project.suffix == ".dawproject" and not a.project.exists(),
        "choose a fresh project path",
    )
    sys.path.insert(0, str(a.forge.resolve()))
    from music import build_dawproject_bytes

    rows = {r["sha"]: r for r in panel()}
    require(a.sha in rows, "unknown item")
    path = next(file for file, key, *_ in jobs(a.root) if key == a.sha)
    verify(path, a.sha)
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-threads",
            "1",
            "-i",
            str(path),
            "-ac",
            "2",
            "-ar",
            str(SR),
            "-f",
            "f32le",
            "-",
        ]
    )
    x = np.frombuffer(raw, "<f4").reshape(-1, 2)
    events = json.loads(Path("beta4/results/events.json").read_text())[a.sha]
    data = run(
        build_dawproject_bytes,
        x,
        a.sha,
        events,
        int(rows[a.sha]["meter"] or 0),
        save=a.project,
    )
    if a.bounce:
        data["external_return"] = compare(x, a.bounce)
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
