"""Aggregate measured operations. Exploratory score, no model-specific tuning."""

import csv, json, math, sys, collections
from pathlib import Path
import numpy as np
from alpha.report import resample
from beta5.engine import require, sha

TASKS = "import forge host grid loop_first loop_middle loop_last mono headroom offset pcm24 pcm16 slow fast down up compress2 compress6 skip back repeat trim0 trim1 trim2 snap src48 stem_bus stem_sum stem_gain".split()
COMMON = "headroom offset skip back repeat trim0 trim1 trim2".split()


def write(file, rows):
    with file.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def score(base, count, weight=0.10):
    return (1 - weight) * base + weight * 100 * math.exp(-count / 8)


def inspect(rows, pcm):
    require([r["test"] for r in rows] == TASKS, "inventory")
    for r in rows:
        name = r["test"]
        if name in TASKS[:3]:
            require(r["pcm"] == pcm, "PCM")
        if name in COMMON:
            require(r["status"] == "ok" and "before" in r, "common")
        if name.startswith("stem_"):
            require(r["status"] == "no_native_set", "stem coverage")
        elif r["status"] != "ok":
            require(
                (name.startswith("loop_") and r["status"] == "no_span")
                or (name in ["snap", "grid"] and r["status"] == "no_grid"),
                "unexpected missing",
            )
        if (
            name in COMMON
            or (name.startswith("loop_") or name == "snap")
            and r["status"] == "ok"
        ):
            require("after" in r and "before" in r, "measurement")
        if "before" in r:
            require(("action" in r) == (r["before"] > r["limit"]), "trigger")
            if "action" in r:
                require(r["repair_ms"] > 0 and len(r["render_sha"]) == 64, "repair")
    return sum("action" in r for r in rows if r["test"] in COMMON)


def main(src, control, out):
    out.mkdir(exist_ok=True)
    for line in Path("beta53/baseline.sha256").read_text().splitlines():
        digest, name = line.split()
        require(sha(Path(name).read_bytes()) == digest, "baseline")
    data = json.loads(Path("beta51/results/events.json").read_text())
    with open("beta51/results/tracks.csv") as f:
        panel = list(csv.DictReader(f))
    require(
        len(panel) == len(data) == 201 and set(data) == {t["sha"] for t in panel},
        "panel",
    )
    controls = json.loads(control.read_text())
    require(
        len(controls) == len({r["case"] for r in controls}) == 13
        and all(
            len(r["buses"]) == 6
            and r["null_max"] == 0
            and abs(r["bass_db"] + 3) < 0.0001
            for r in controls
        ),
        "stems",
    )
    write(
        out / "controls.csv",
        [
            dict(
                case=r["case"],
                buses=len(r["buses"]),
                null_max=r["null_max"],
                bass_db=r["bass_db"],
            )
            for r in controls
        ],
    )
    tracks = []
    bytask = collections.defaultdict(list)
    with (out / "events.jsonl").open("w") as f:
        for t in panel:
            k = t["sha"]
            d = json.loads((src / (k + ".json")).read_text())
            rows = d["rows"]
            n = inspect(rows, data[k]["pcm_sha"])
            f.write(
                json.dumps(dict(sha=k, **d), allow_nan=False, separators=(",", ":"))
                + "\n"
            )
            for r in rows:
                bytask[r["test"]].append(r)
            base = float(t["beta51"])
            tracks.append(
                dict(
                    sha=k,
                    group=t["group"],
                    brief=t["brief"],
                    beta51=base,
                    beta53=score(base, n),
                    common_actions=n,
                    all_actions=sum("action" in r for r in rows),
                    repair_ms=sum(r.get("repair_ms", 0) for r in rows),
                    residuals=sum(
                        r["after"] > r["limit"] for r in rows if "after" in r
                    ),
                    executed=sum(r["status"] == "ok" for r in rows),
                    inherited_timing=int(t["state"] == "carried"),
                )
            )
    write(out / "tracks.csv", tracks)
    write(
        out / "coverage.csv",
        [
            dict(
                task=k,
                executed=sum(r["status"] == "ok" for r in rows),
                actions=sum("action" in r for r in rows),
                unresolved=sum(r["after"] > r["limit"] for r in rows if "after" in r),
                repair_ms=sum(r.get("repair_ms", 0) for r in rows),
            )
            for k, rows in bytask.items()
        ],
    )
    models = sorted({r["group"] for r in tracks} - {"references"})
    require(len(models) == 9, "models")
    summary = []
    cube = []
    for g in models + ["references"]:
        a = sorted([r for r in tracks if r["group"] == g], key=lambda r: r["brief"])
        counts = collections.Counter(r["brief"] for r in a)
        if g != "references":
            require(len(counts) == 6 and set(counts.values()) == {3}, "briefs")
            if cube:
                require(set(counts) == briefs, "matching briefs")
            briefs = set(counts)
            cube.append([r["beta53"] for r in a])
        else:
            require(len(a) == 39, "references")
        avg = lambda field: float(np.mean([r[field] for r in a]))
        summary.append(
            dict(
                group=g,
                n=len(a),
                beta51=avg("beta51"),
                beta53=avg("beta53"),
                delta=avg("beta53") - avg("beta51"),
                actions_per_8=avg("common_actions"),
                total_actions=sum(r["all_actions"] for r in a),
                repair_ms=avg("repair_ms"),
                **{
                    "w" + str(w): np.mean(
                        [score(r["beta51"], r["common_actions"], w / 100) for r in a]
                    )
                    for w in [5, 20]
                },
            )
        )
    draws = resample(np.array(cube).reshape(9, 6, 3))
    for field in ["beta51", "beta53", "w5", "w20"]:
        for i, r in enumerate(sorted(summary[:-1], key=lambda r: -r[field]), 1):
            r["rank_" + field] = i
    order = sorted(summary[:-1], key=lambda r: -r["beta53"])
    write(out / "summary.csv", order + [summary[-1]])
    contrasts = []
    for a, b in zip(order, order[1:]):
        i, j = [models.index(r["group"]) for r in [a, b]]
        lo, hi = np.percentile(draws[:, i] - draws[:, j], [2.5, 97.5])
        contrasts.append(
            dict(
                first=models[i],
                second=models[j],
                gap=a["beta53"] - b["beta53"],
                low=lo,
                high=hi,
            )
        )
    write(out / "adjacent.csv", contrasts)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
