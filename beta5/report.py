"""Paired grid diagnostics. No Core scores or model signals enter selection."""

import csv
import json
import sys
from pathlib import Path
from statistics import median

import numpy as np

from .engine import SR, require
from .run import panel


def test_tempo(loop, t, meter):
    # Exclude the tested loop, including both boundary timestamps.
    t = np.array(t)
    future = t[t > (loop["end"] + 0.5) / SR]
    n = 8 * meter
    if len(future) <= n:
        return {}
    dt = np.diff(future)
    period = np.median(dt)
    valid = (dt > period * 0.5) & (dt < period * 1.5)
    starts = np.flatnonzero(np.convolve(valid.astype(int), np.ones(n), "valid") == n)
    if not len(starts):
        return {}
    duration = np.median(future[starts + n] - future[starts]) / n

    def error(interval):
        bpm = round(60 / interval, 2)
        return abs(loop["end"] - loop["start"] - round(n * 60 * SR / bpm)) * 1000 / SR

    return {"short_ms": error(period), "long_ms": error(duration)}


def write(path, rows):
    with path.open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def report(ref, host, out):
    require(ref.resolve() != host.resolve(), "distinct runs required")
    events = json.loads(Path("beta4/results/events.json").read_text())
    rows = []
    evidence = {}
    for r in panel():
        k = r["sha"]
        data = json.loads((ref / (k + ".json")).read_text())
        require(
            data["sha"] == k and data == json.loads((host / (k + ".json")).read_text()),
            "host mismatch",
        )
        evidence[k] = data
        loops = data["loops"]
        d = {
            "sha": k,
            "group": r.get("model", "references"),
            "seconds": data["seconds"],
            "fallback": int(r["fallback"]),
            "anchors": int(r["anchor_count"]),
            "loops": len(loops),
            "matched_ends": sum(e["confirmed_end"] for e in loops),
            "first_ms": abs(loops[0]["drift_ms"]) if loops else None,
            "short_ms": None,
            "long_ms": None,
        }
        if loops:
            d.update(test_tempo(loops[0], events[k]["beats"], data["meter"]))
        rows.append(d)
    require(len(rows) == len(evidence) == 201, "incomplete")
    out.mkdir(exist_ok=True)
    (out / "events.json").write_text(
        json.dumps(evidence, indent=2, allow_nan=False) + "\n"
    )
    write(out / "tracks.csv", rows)
    summary = []
    for label in [
        "AI",
        "references",
        *sorted({r["group"] for r in rows if r["group"] != "references"}),
    ]:
        a = [
            r
            for r in rows
            if (r["group"] != "references" if label == "AI" else r["group"] == label)
        ]
        b = [r for r in a if r["loops"]]
        c = [r for r in b if r["long_ms"] is not None]
        rec = {
            "group": label,
            "files": len(a),
            "minutes": round(sum(r["seconds"] for r in a) / 60, 2),
            "anchored": sum(r["anchors"] > 0 for r in a),
            "eligible": len(b),
            "no_fallback": sum(not r["fallback"] for r in b),
            "loops": sum(r["loops"] for r in a),
            "matched_ends": sum(r["matched_ends"] for r in a),
            "first_median": round(median(r["first_ms"] for r in b), 2) if b else None,
            "paired": len(c),
        }
        for method in ("short", "long"):
            x = [r[method + "_ms"] for r in c]
            rec[method + "_median"] = round(median(x), 2) if c else None
            rec[method + "_within70"] = sum(v <= 70 for v in x)
        rec["improved"] = sum(r["long_ms"] < r["short_ms"] for r in c)
        summary.append(rec)
    write(out / "summary.csv", summary)


if __name__ == "__main__":
    report(*map(Path, sys.argv[1:]))
