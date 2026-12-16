"""Reconcile frozen score before substituting observed beat evidence only."""

import csv
import itertools
import json
import sys
from pathlib import Path
from statistics import mean, median

import numpy as np

from alpha.report import resample
from alpha2.clock import DT, analyze
from alpha4.report import DOMAINS
from alpha6.core import core
from beta2.adaptive import score
from beta2.replay import verify
from beta5.engine import SR, require
from beta5.report import write
from beta5.run import panel

from .grid import tempo


def load(path):
    return json.loads(Path(path).read_text())


def indexed(path, key):
    with open(path) as f:
        return {r[key]: r for r in csv.DictReader(f)}


def paired(old, t, m):
    if not old["loops"]:
        return {}
    edit = old["loops"][0]
    t = np.asarray(t)
    future = t[t > (edit["end"] + 0.5) / SR]
    if len(future) <= 8 * m:
        return {}
    b, mode = tempo(future, m)

    def error(bpm):
        return (
            abs(edit["end"] - edit["start"] - round(8 * m * 60 * SR / bpm)) * 1000 / SR
        )

    return {
        "short": error(round(60 / np.median(np.diff(future)), 2)),
        "adaptive": error(b),
        "estimator": mode,
    }


def build(root, folder, out):
    for line in Path("beta51/baseline.sha256").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        verify(Path(name), digest)
    controls = load("beta5/results/events.json")
    beats = load("beta4/results/events.json")
    tracks = indexed("alpha7/results/tracks.csv", "track")
    refs = indexed("beta1/results/references.csv", "sha256")
    rows = []
    records = {}
    for row in panel():
        k = row["sha"]
        data = load(folder / (k + ".json"))
        records[k] = data
        old = controls[k]
        require(k == data["sha"] and old["pcm_sha"] == data["pcm_sha"], "mismatch")
        prop = data["proposal"]
        values = tracks[row["track"]] if "track" in row else refs[k]
        parts = {p: float(values[p]) for p in DOMAINS}
        parts["timing"] = float(row["timing4"] or row["timing3"])
        initial = float(row["beta4"])
        require(abs(core(parts) - initial) < 1e-8, "baseline")
        state = "carried"
        if not int(row["fallback"]):
            obs = load(root / "b3raw" / (k + ".json"))
            require(obs["sha"] == k, "flux")
            seconds = obs["seconds"]
            z = np.interp(
                np.arange(0, seconds, DT) * 100,
                np.arange(len(obs["flux"])),
                obs["flux"],
            )

            def timing(g, z=z, seconds=seconds):
                t = np.array(g["beats"])
                c = analyze(t, g["downbeats"], z, seconds)
                return score(t, c)["adaptive"]

            require(abs(timing(beats[k]) - parts["timing"]) < 1e-7, "clock replay")
            parts["timing"] = timing(prop["grid"])
            state = "recomputed"
        value = core(parts)
        r = {
            "sha": k,
            "group": row.get("model", "references"),
            "brief": row.get("brief", ""),
            "beta50": initial,
            "beta51": value,
            "delta": value - initial,
            "state": state,
            "choice": prop["choice"],
            "opening": int(prop["opening"]),
            "mode": prop["mode"],
            "old": len(old["loops"]),
            "new": len(data["loops"]),
            "short": None,
            "adaptive": None,
            "estimator": None,
        }
        r.update(paired(old, beats[k]["beats"], old["meter"]))
        rows.append(r)
    require(len(records) == 201, "panel")
    out.mkdir(exist_ok=True)
    write(out / "tracks.csv", rows)
    (out / "events.json").write_text(json.dumps(records, allow_nan=False) + "\n")
    models = sorted({x["group"] for x in rows[:162]})
    summary = []
    for label in models + ["AI", "references"]:
        a = rows[:162] if label == "AI" else [r for r in rows if r["group"] == label]
        p = [r for r in a if r["adaptive"] is not None]
        summary.append(
            {
                "group": label,
                "n": len(a),
                "base": mean(r["beta50"] for r in a),
                "candidate": mean(r["beta51"] for r in a),
                "changed": sum(abs(r["delta"]) > 1e-8 for r in a),
                "carried": sum(r["state"] == "carried" for r in a),
                "opening": sum(r["opening"] for r in a),
                "old": sum(bool(r["old"]) for r in a),
                "new": sum(bool(r["new"]) for r in a),
                "loops": sum(r["new"] for r in a),
                "paired": len(p),
                "short": median(r["short"] for r in p),
                "adaptive": median(r["adaptive"] for r in p),
                "before": sum(r["short"] <= 70 for r in p),
                "after": sum(r["adaptive"] <= 70 for r in p),
            }
        )
    write(out / "summary.csv", summary)
    order = sorted(rows[:162], key=lambda x: (x["group"], x["brief"]))
    draws = resample(np.array([r["beta51"] for r in order]).reshape(9, 6, 3))
    contrasts = []
    ranking = sorted(range(9), key=lambda i: -summary[i]["candidate"])
    for i, j in itertools.pairwise(ranking):
        lo, hi = np.percentile(draws[:, i] - draws[:, j], [2.5, 97.5])
        contrasts.append(
            {"first": models[i], "second": models[j], "low": lo, "high": hi}
        )
    write(out / "adjacent.csv", contrasts)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
