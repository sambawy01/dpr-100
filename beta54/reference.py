"""Private distribution summaries. No names, audio, or raw tags in published tables."""

from pathlib import Path
import sys, collections
import numpy as np
from beta54.report import read, write, load, avg, require
from beta54.policy import work
from beta53.report import inspect


def summarize(roots, trackfile, out):
    seen = set()
    panel = read(trackfile)
    groups = collections.defaultdict(list)
    data = []
    baseline = load("beta51/results/events.json")
    blocked = {r["pcm_sha"] for r in baseline.values()}
    for root in roots:
        for m in load(root / "catalog.json"):
            if m["pcm"] in seen:
                continue
            require(m["pcm"] not in blocked, "cross-panel duplicate")
            seen.add(m["pcm"])
            rows = load(root / (m["sha"] + ".json"))["rows"]
            inspect(rows, m["pcm"])
            d = dict(**m, **work(rows))
            data.append(d)
            groups["Beatport"].append(d)
            groups["tag " + d["genre"]].append(d)
    for t in panel:
        groups["catalog" if t["group"] == "references" else "AI"].append(t)
    summary = []
    for group, items in groups.items():
        cuts = [int(t["cuts"]) for t in items]
        summary.append(
            dict(
                group=group,
                n=len(items),
                mean=avg(items, "cuts"),
                median=np.median(cuts),
                p10=np.percentile(cuts, 10),
                p90=np.percentile(cuts, 90),
                headroom=avg(items, "headroom"),
                dc=avg(items, "offset"),
                executed=sum(int(t["executed"]) for t in items),
            )
        )
    write(out, summary)
    print(
        len(data),
        sum(m["seconds"] for m in data) / 60,
        collections.Counter((m["rate"], m["bitrate"]) for m in data),
        min(m["bpm"] for m in data),
        max(m["bpm"] for m in data),
    )


if __name__ == "__main__":
    summarize(list(map(Path, sys.argv[3:])), Path(sys.argv[1]), Path(sys.argv[2]))
