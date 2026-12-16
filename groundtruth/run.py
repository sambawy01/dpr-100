"""Offline detector challenge. Labels enter only after inference."""

import csv
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import find_peaks, resample_poly

from alpha.beats import process
from alpha2.clock import DT, analyze
from alpha2.sources import translation
from alpha4.lab import bands
from alpha7.continuity import continuity
from alpha7.pitch import pitch
from beta2.adaptive import score
from beta3.engines import decode, extract
from beta3.ensemble import f1, fuse
from beta4.features import frames
from beta4.grid import resolve

from .source import SR, check, digest, render

SUITE = [
    (s, b, 16)
    for s in ("straight", "static", "swing", "broken")
    for b in (90, 120, 150)
]
SUITE.append(("straight", 120, 80))
STEP = 6174


def infer(path, models):
    sha = digest(path)
    process((path, sha, None, models, path.parent))
    with np.load(path.parent / (sha + ".npz")) as z:
        neural, down = [
            find_peaks(row, height=0, distance=k)[0] / 50
            for row, k in zip(z["logits"], (12, 38))
        ]
    d = extract(decode(path))
    s = fuse(neural, d)
    x = np.frombuffer(
        subprocess.check_output(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                str(path),
                "-ar",
                "6000",
                "-ac",
                "1",
                "-f",
                "f32le",
                "-",
            ]
        ),
        "<f4",
    )
    t, phase, bars = resolve(s["events"], *frames(x), down)
    a = bars["anchors"]
    value = None
    if s["timing"] is not None and phase["phase"] != "conflict" and len(t) >= 24:
        z = np.interp(
            np.arange(0, d["seconds"], DT) * 100, np.arange(len(d["flux"])), d["flux"]
        )
        value = score(t, analyze(t, a, z, d["seconds"]))["adaptive"]
    return (
        {
            "sha256": sha,
            "phase": phase["phase"],
            "source": bars["source"],
            "confidence": s["confidence"],
            "timing": value,
        },
        t,
        a,
    )


def cut_eval(x, at=None, ch=None, width=None):
    events = [
        e
        for e in continuity(resample_poly(x, 40, 147, axis=0).astype("f"), [])["events"]
        if e["units"] > 0
    ]
    matches = [
        e for e in events if e["channel"] == ch and abs(e["ms"] - at * 1000 / SR) <= 5
    ]
    return {
        "sample": at,
        "channel": ch,
        "width_samples": width,
        "hit": int(bool(matches)),
        "extra": len(events) - int(bool(matches)),
        "detections": json.dumps([[e["ms"], e["channel"], e["width"]] for e in events]),
    }


def job(args):
    root, models, out, (style, bpm, bars) = args
    key = f"{style}-{bpm}-{bars}"
    folder = out / key
    mix, label = render(folder, root, style, bpm, bars)
    at = label["beats"][2 * bars]
    rows = []
    for step, name in [(0, "mix"), (STEP, "splice")]:
        path = folder / (name + ".wav")
        if step:
            wavfile.write(
                path, SR, np.vstack([mix[:at], np.zeros((step, 2), "f"), mix[at:]])
            )
        metrics, t, a = infer(path, models)
        ref = np.array(label["beats"])
        ref = (ref + (ref >= at) * step) / SR
        rows.append(
            dict(
                case=key,
                insert_at=at,
                insert_samples=step,
                **metrics,
                beat_f1=f1(t, ref, 0.07),
                bar_f1=f1(a, ref[::4], 0.07),
                observed=json.dumps(list(map(float, t))),
                anchors=json.dumps(a),
            )
        )
    cuts = [dict(case=key, **cut_eval(mix))]
    for ch, w in [("L", 441), ("R", 882), ("both", 441), ("both", 882)]:
        y = mix.copy()
        i = at + 2646
        y[i : i + w, {"L": 0, "R": 1, "both": slice(None)}[ch]] = 0
        cuts.append(dict(case=key, **cut_eval(y, i, ch, w)))
    # Keep spectral windows bounded, also on the long-form check.
    stereo = []
    for gain in (1, 0.5, -1):
        x = mix[: SR * 12].copy()
        x[:, 1] *= gain
        stereo.append(dict(case=key, right_gain=gain, **translation(*bands(x))))
    print(key, flush=True)
    return rows, cuts, stereo


def tones():
    t = np.arange(12000 * 8) / 12000
    for hz in [220, 330, 440]:
        for mod in (0, 5.5, 24):
            f = hz * 2 ** (40 * np.sin(2 * np.pi * mod * t) / 1200)
            y = 0.25 * np.sin(2 * np.pi * np.cumsum(f) / 12000)
            for am in [0, 0.6]:
                x = y * (1 + am * np.sin(2 * np.pi * 6 * t))
                try:
                    r = pitch(np.stack([x, x], axis=1).astype("f"))
                except ValueError as e:
                    if str(e) != "insufficient pitch evidence":
                        raise
                    r = {
                        "harmony": None,
                        "windows": 0,
                        "median": None,
                        "p90": None,
                        "over12": None,
                    }
                yield dict(hz=hz, mod_hz=mod, tremolo=am, **r)


def save(path, rows):
    with path.open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def run(root, models, out):
    check(root)
    out.mkdir(parents=True, exist_ok=False)
    save(out / "tones.csv", list(tones()))
    with ProcessPoolExecutor(2) as pool:
        results = list(pool.map(job, [(root, models, out, c) for c in SUITE]))
    for name, group in zip(["grid", "cuts", "stereo"], zip(*results)):
        save(out / (name + ".csv"), [r for block in group for r in block])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
