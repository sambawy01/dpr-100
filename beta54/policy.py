"""Development policy locked before model aggregation."""

import math, statistics
from beta5.engine import require
from beta53.report import COMMON
from alpha6.core import core

CUTS = COMMON[2:]


def consensus(t, valid):
    # Never fill abstentions with artificial landmarks or manufacture timing points.
    if not valid or not all(t[k] for k in ["old", "gpu", "new"]):
        return "carry", None
    values = [t[k]["adaptive"] for k in ["old", "gpu", "new"]]
    if min(t["beat_f1"], t["gpu_f1"]) < 0.85:
        return "phase_review", None
    if max(values) - min(values) > 2:
        return "clock_review", None
    return "median", statistics.median(values)


def combine(base, parts, t, valid, cuts):
    require(0 <= cuts <= 6, "cost")
    action, value = consensus(t, valid)
    candidate = base if value is None else float(core(dict(parts, timing=value)))
    utility = 100 * math.exp(-cuts / 6)
    return dict(
        decision=action,
        core54=candidate,
        beta54=0.9 * candidate + 0.1 * utility,
        w05=0.95 * candidate + 0.05 * utility,
        w20=0.8 * candidate + 0.2 * utility,
        no_timing_update=0.9 * base + 0.1 * utility,
    )


def work(rows):
    by = {r["test"]: r for r in rows}
    require(all(by[k]["status"] == "ok" for k in COMMON), "cut coverage")
    return dict(
        cuts=sum("action" in by[k] for k in CUTS),
        headroom=int("action" in by["headroom"]),
        offset=int("action" in by["offset"]),
        actions=sum("action" in r for r in rows),
        executed=sum(r["status"] == "ok" for r in rows),
        residuals=sum(r["after"] > r["limit"] for r in rows if "after" in r),
        repair_ms=sum(r.get("repair_ms", 0) for r in rows),
    )
