"""Render supplied aligned stereo stems, checking the sum and an isolated gain edit."""

import json, sys, io
from pathlib import Path
import numpy as np
import soundfile as sf
from beta5.engine import require, render, reopen, sha, SR
from music import build_dawproject_bytes


def evaluate(mix, parts, bpm, meter, role, stop):
    ref, sr = sf.read(io.BytesIO(mix), dtype="float32", always_2d=True)
    require(
        sr == SR
        and ref.shape[1] == 2
        and 0 < stop < len(ref)
        and role in parts
        and len(parts) >= 2,
        "aligned stem set",
    )
    require(np.isfinite(ref).all(), "mix")
    session = dict(
        rate=SR, frames=len(ref), meter=meter, loops=[], input_sha256=sha(mix)
    )
    project = build_dawproject_bytes("DPR Beta 5.3 stems", bpm, parts, audit=session)
    dry = np.zeros_like(ref)
    edited = np.zeros_like(ref)
    hashes = {}
    for name, x in zip(parts, reopen(project, session, bpm, parts), strict=True):
        y = render(x)
        require(np.array_equal(y, x), "stem routing")
        hashes[name] = sha(y)
        dry += y
        if name == role:
            level = np.linalg.norm(y[:stop])
            require(level > 0, "silent target")
            y[:stop] *= 10 ** (-3 / 20)
            db = float(20 * np.log10(np.linalg.norm(y[:stop]) / level))
        edited += y
    require(np.array_equal(edited[stop:], dry[stop:]), "gain spill")
    return dict(stem_bus=hashes, stem_sum=float(abs(dry - ref).max()), stem_gain=db)


def controls(root, out):
    result = []
    for case in json.loads(Path("groundtruth/results/inventory.json").read_text()):
        folder = root / case
        truth = json.loads((folder / "truth.json").read_text())
        files = {
            k: (folder / (k + ".wav")).read_bytes()
            for k in ["kick", "snare", "hat", "bass", "keys", "pluck", "mix"]
        }
        require(
            all(sha(v) == truth["sha256"][k + ".wav"] for k, v in files.items()),
            "source",
        )
        mix = files.pop("mix")
        r = evaluate(
            mix, files, int(case.split("-")[1]), 4, "bass", truth["downbeats"][8]
        )
        result.append(
            dict(
                case=case,
                null_max=r["stem_sum"],
                bass_db=r["stem_gain"],
                buses=r["stem_bus"],
            )
        )
    out.write_text(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    controls(*map(Path, sys.argv[1:]))
