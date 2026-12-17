"""Independent count and arithmetic checks on the public replay."""

import json, math, sys
from pathlib import Path
from beta54.report import load, read, avg, require
from beta53.report import inspect
from beta54.policy import work


def audit(out):
    baseline = load("beta51/results/events.json")
    panel = {t["sha"]: t for t in read(out / "tracks.csv")}
    seen = set()
    for line in (out / "events.jsonl").read_text().splitlines():
        d = json.loads(line)
        json.dumps(d, allow_nan=False)
        k = d["sha"]
        require(k not in seen, "duplicate")
        seen.add(k)
        inspect(d["rows"], baseline[k]["pcm_sha"])
        w = work(d["rows"])
        t = panel[k]
        require(all(float(t[name]) == val for name, val in w.items()), "edits")
        require(
            abs(
                float(t["beta54"])
                - 0.9 * float(t["core54"])
                - 10 * math.exp(-w["cuts"] / 6)
            )
            < 1e-8,
            "arithmetic",
        )
    require(len(seen) == 201 and seen == set(panel) == set(baseline), "panel")
    for s in read(out / "summary.csv"):
        a = [t for t in panel.values() if t["group"] == s["group"]]
        require(
            len(a) == int(s["n"]) and abs(avg(a, "beta54") - float(s["beta54"])) < 1e-8,
            "model",
        )
    for name, n in [
        ("controls", 13),
        ("stress", 144),
        ("probes", 96),
        ("boundaries", 7839),
        ("coverage", 29),
    ]:
        require(len(read(out / (name + ".csv"))) == n, name)
    print("Verified", len(seen), "recordings")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
