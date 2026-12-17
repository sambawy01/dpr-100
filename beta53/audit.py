"""Verify committed measurements and contrast weighting assumptions without audio."""

import csv, json, sys
from pathlib import Path
import numpy as np
from beta53.report import inspect, score, require, write, COMMON


def audit(out):
    baseline = json.loads(Path("beta51/results/events.json").read_text())
    with (out / "tracks.csv").open() as f:
        tracks = {r["sha"]: r for r in csv.DictReader(f)}
    seen = set()
    groups = {}
    for line in (out / "events.jsonl").read_text().splitlines():
        data = json.loads(line)
        json.dumps(data, allow_nan=False)
        k = data["sha"]
        require(k not in seen, "duplicate")
        seen.add(k)
        t = tracks[k]
        n = inspect(data["rows"], baseline[k]["pcm_sha"])
        base = float(t["beta51"])
        require(float(t["beta53"]) == score(base, n), "score replay")
        rows = {r["test"]: r for r in data["rows"]}
        require(
            len(baseline[k]["loops"])
            == sum(
                r["status"] == "ok"
                for name, r in rows.items()
                if name.startswith("loop_")
            ),
            "spans",
        )
        for name in ["slow", "fast", "up", "down"]:
            require(abs(rows[name]["duration_error_ms"]) < 60, "warp duration")
        # Same total weight assigned to joins, trims, gain and DC correction.
        cost = np.array([int("action" in rows[name]) for name in COMMON])
        balanced = (cost[0] + cost[1] + cost[2:5].mean() + cost[5:].mean()) * 2
        no_gain = cost[1:].mean() * 8
        joins = cost[2:].mean() * 8
        groups.setdefault(t["group"], []).append(
            [
                base,
                score(base, n),
                score(base, balanced),
                score(base, no_gain),
                score(base, joins),
            ]
        )
    require(seen == set(baseline) == set(tracks), "completeness")
    names = ["baseline", "equal_actions", "equal_families", "exclude_gain", "cuts_only"]
    rows = [
        dict(group=g, **dict(zip(names, np.mean(a, axis=0), strict=True)))
        for g, a in groups.items()
    ]
    write(out / "sensitivity.csv", rows)
    print(len(seen), "verified")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
