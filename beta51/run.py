import csv
import json
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from beta2.replay import jobs, verify
from beta5.engine import SR, require

from .grid import propose
from .render import run


def job(args):
    path, key, events, meter, out, host = args
    from music import build_dawproject_bytes

    verify(path, key)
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
    grid = propose(events, meter, host[0], host[1], x)
    result = run(
        build_dawproject_bytes, x, key, grid["grid"], grid["meter"], grid["bpm"]
    )
    result["proposal"] = grid
    (out / (key + ".json")).write_text(json.dumps(result, allow_nan=False))
    return key


def panel():
    rows = []
    for name in ("tracks", "references"):
        with open("beta4/results/" + name + ".csv") as f:
            rows.extend(csv.DictReader(f))
    return rows


def main(root, forge, out, host=None):
    require(host is None or str(host) == "host", "use host for JUCE")
    sys.path.insert(0, str(forge.resolve()))
    import music

    require(
        Path(music.__file__).resolve() == (forge / "music.py").resolve(), "Forge module"
    )
    out.mkdir(exist_ok=False)
    start = time.monotonic()
    events = json.loads(Path("beta4/results/events.json").read_text())
    meters = {r["sha"]: int(r["meter"] or 0) for r in panel()}
    n = json.loads(Path("beta2/results/evidence.json").read_text())
    v = json.loads(Path("beta3/results/events.json").read_text())
    batch = [(p, k, events[k], meters[k], out, (n[k], v[k])) for p, k, *_ in jobs(root)]
    require(
        len(batch) == len(meters) == 201 and {r[1] for r in batch} == set(meters),
        "panel",
    )
    with ProcessPoolExecutor(3) as pool:
        for i, k in enumerate(pool.map(job, batch), 1):
            print(i, k[:8], round(time.monotonic() - start, 2), flush=True)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
