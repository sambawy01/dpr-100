"""Replay only validated IDs, produce anonymized control distributions and cluster intervals."""

import sys, json, csv, hashlib, collections
import numpy as np
from pathlib import Path
from alpha.report import resample
from beta53.report import inspect, write, require
from beta54.policy import combine, work
from alpha4.report import DOMAINS
from alpha6.core import core


def load(p):
    return json.loads(Path(p).read_text())


def read(p):
    with Path(p).open() as f:
        return list(csv.DictReader(f))


def check(root, manifest):
    for line in Path(manifest).read_text().splitlines():
        digest, name = line.split()
        require(hashlib.sha256((root / name).read_bytes()).hexdigest() == digest, name)


def avg(items, k):
    return float(np.mean([float(r[k]) for r in items]))


def summarize(tracks, out):
    models = sorted(set(r["group"] for r in tracks) - {"references"})
    require(len(models) == 9, "models")
    keys = [
        "beta53",
        "beta54",
        "core54",
        "w05",
        "w20",
        "no_timing_update",
        "cuts",
        "headroom",
        "offset",
        "actions",
        "repair_ms",
    ]
    summary = []
    cubes = []
    for group in models + ["references"]:
        a = sorted([r for r in tracks if r["group"] == group], key=lambda r: r["brief"])
        if group != "references":
            require(
                len(a) == 18
                and len(set(r["brief"] for r in a)) == 6
                and all(
                    n == 3 for n in collections.Counter(r["brief"] for r in a).values()
                ),
                "briefs",
            )
            if cubes:
                require(briefs == [r["brief"] for r in a], "matching")
            briefs = [r["brief"] for r in a]
            cubes.append([[r["beta53"], r["beta54"]] for r in a])
        else:
            require(len(a) == 39, "ref")
        summary.append(
            dict(
                group=group,
                n=len(a),
                **{k: avg(a, k) for k in keys},
                updated=sum(r["decision"] == "median" for r in a),
            )
        )
    for k in keys[:6]:
        for i, r in enumerate(sorted(summary[:-1], key=lambda r: -r[k]), 1):
            r["rank_" + k] = i
    draws = [
        resample(z) for z in np.array(cubes).reshape(9, 6, 3, 2).transpose(3, 0, 1, 2)
    ]
    order = sorted(summary[:-1], key=lambda r: -r["beta54"])
    adjacent = []
    for i, r in enumerate(summary):
        r["delta"] = r["beta54"] - r["beta53"]
        if i < 9:
            r["change_lo"], r["change_hi"] = np.percentile(
                draws[1][:, i] - draws[0][:, i], [2.5, 97.5]
            )
    for a, b in zip(order, order[1:]):
        i, j = [models.index(r["group"]) for r in [a, b]]
        lo, hi = np.percentile(draws[1][:, i] - draws[1][:, j], [2.5, 97.5])
        adjacent.append(
            dict(
                first=models[i],
                second=models[j],
                gap=a["beta54"] - b["beta54"],
                lo=lo,
                hi=hi,
            )
        )
    write(out / "summary.csv", order + [summary[-1]])
    write(out / "adjacent.csv", adjacent)


def main(folder, gpu, out):
    check(Path("."), "beta54/frozen.sha256")
    check(gpu, "beta54/gpu.sha256")
    tracks = read("beta53/results/tracks.csv")
    old = load("beta51/results/events.json")
    times = {r["sha"]: r for r in load(out / "timing.json")}
    gm = {
        r["sha"]: r
        for name in ["tracks", "references"]
        for r in read(gpu / (name + ".csv"))
    }
    parts = {r["track"]: r for r in read("alpha7/results/tracks.csv")}
    parts.update({r["sha256"]: r for r in read("beta1/results/references.csv")})
    ids = {r["sha"]: r["track"] for r in read("beta4/results/tracks.csv")}
    require(
        set(times) == set(old) == set(gm) == {r["sha"] for r in tracks}
        and len(tracks) == 201,
        "inputs",
    )
    measured = []
    task = collections.defaultdict(list)
    with (out / "events.jsonl").open("w") as log:
        for r in tracks:
            k = r["sha"]
            d = load(folder / (k + ".json"))
            inspect(d["rows"], old[k]["pcm_sha"])
            for q in d["rows"]:
                task[q["test"]].append(q)
            log.write(
                json.dumps(dict(sha=k, **d), allow_nan=False, separators=(",", ":"))
                + "\n"
            )
            p = {col: float(parts[ids.get(k, k)][col]) for col in DOMAINS}
            timing = times[k]
            base = float(r["beta51"])
            if r["inherited_timing"] == "0":
                require(
                    abs(core(dict(p, timing=timing["old"]["adaptive"])) - base) < 1e-7,
                    "core baseline",
                )
            ok = r["inherited_timing"] == "0" and gm[k]["reason"] == "accepted"
            if ok:
                require(
                    abs(timing["gpu"]["adaptive"] - float(gm[k]["timing"])) < 1e-7,
                    "gpu",
                )
            w = work(d["rows"])
            measured.append(
                dict(
                    sha=k,
                    group=r["group"],
                    brief=r["brief"],
                    beta51=base,
                    beta53=float(r["beta53"]),
                    **w,
                    **combine(base, p, timing, ok, w["cuts"]),
                )
            )
    write(out / "tracks.csv", measured)
    summarize(measured, out)
    write(
        out / "coverage.csv",
        [
            dict(
                task=k,
                executed=sum(i["status"] == "ok" for i in a),
                actions=sum("action" in i for i in a),
                residuals=sum(i["after"] > i["limit"] for i in a if "after" in i),
            )
            for k, a in task.items()
        ],
    )
    boundaries = read(out / "boundaries.csv")
    groups = []
    for brief in sorted(set(t["brief"] for t in measured)):
        a = [t for t in measured if t["brief"] == brief]
        ks = {t["sha"] for t in a}
        cases = [q for q in boundaries if q["sha"] in ks]
        for mode, amp in sorted(set((q["mode"], q["amp"]) for q in cases)):
            sub = [q for q in cases if q["mode"] == mode and q["amp"] == amp]
            groups.append(
                dict(
                    brief=brief or "references",
                    amp=amp,
                    direction=mode,
                    n=len(sub),
                    before=avg(sub, "previous"),
                    after=avg(sub, "current"),
                    mean_cuts=avg(a, "cuts"),
                )
            )
    write(out / "strata.csv", groups)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
