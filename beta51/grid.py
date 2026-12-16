import numpy as np

from beta3.ensemble import f1, pairs
from beta5.engine import SR, schedule


def tempo(t, meter):
    t = np.asarray(t)
    if len(t) < 2:
        return 120.0, "unset"
    d = np.diff(t)
    p = np.median(d)
    n = 8 * meter
    if len(d) < 2 * n:
        return round(60 / p, 2), "short"
    ok = (
        np.convolve(((d > 0.5 * p) & (d < 1.5 * p)).astype(int), np.ones(n), "valid")
        == n
    )
    spans = (t[n:] - t[:-n])[ok] / n
    if len(spans) < n or len(spans) < 0.6 * len(ok):
        return round(60 / p, 2), "short"
    # Steady long spans tolerate quantization of individual events.
    if np.ptp(np.percentile(spans, [10, 90])) < 0.03 * p:
        return round(60 / np.median(spans), 2), "long"
    return round(60 / p, 2), "variable"


def opening(t, a, m, x):
    # Require a stable first bar, expected beat one and an actual boundary attack.
    if not m or len(t) < 10 or not len(a):
        return None
    p = np.median(np.diff(t[:10]))
    if abs(t[0] - p) > 0.045 or np.max(abs(np.diff(t[:10]) - p)) > 0.07:
        return None
    if not np.any(abs(a - t[m - 1]) < 0.001):
        return None
    early = np.mean(x[: int(0.04 * SR)] ** 2)
    if early < 1e-9 or early < 0.25 * np.mean(x[: 2 * SR] ** 2):
        return None
    if np.mean(x[:441] ** 2) < 0.05 * early:
        return None
    return 0.0


def propose(e, m, neural, streams, x):
    t = np.array(e["beats"], float)
    a = np.array(e["downbeats"], float)
    down = np.asarray(neural["down"])
    votes = [neural["times"], streams["dp"], streams["multi"]]
    candidates = []
    if len(t) >= 24:
        mid = (t[1:] + t[:-1]) / 2
        _j, k = pairs(mid, neural["times"], 0.055)
        off = np.array(neural["times"])[k]
        alternatives = {"base": t, "even": t[::2], "odd": t[1::2]}
        if len(off) > 0.7 * len(mid):
            alternatives.update(offbeat=off, double=np.sort(np.r_[t, off]))
        for name, v in zip(("neural", "dp", "multi"), votes):
            alternatives[name] = np.array(v)
        for name, u in alternatives.items():
            if len(u) < 24:
                continue
            dt = np.diff(u)
            period = np.median(dt)
            if (
                not 0.25 <= period <= 1.25
                or np.mean(abs(dt / period - 1) < 0.22) < 0.75
            ):
                continue
            support = np.mean([f1(u, v, 0.07) for v in votes])
            if name != "base" and support < 0.48:
                continue
            ix = np.r_[0, np.cumsum(np.maximum(1, np.rint(dt / period).astype(int)))]
            for meter in (3, 4):
                for r in range(meter):
                    bars = u[ix % meter == r]
                    if len(bars) < 8:
                        continue
                    hits, _ = pairs(bars, down, 0.07)
                    fit = f1(bars, down, 0.07)
                    if (
                        len(hits) < 6
                        or fit < 0.60
                        or hits[-1] - hits[0] < len(bars) * 0.5
                    ):
                        continue
                    candidates.append(
                        (
                            float(
                                0.72 * fit + 0.28 * support + 0.035 * (name == "base")
                            ),
                            name,
                            meter,
                            u,
                            bars[hits],
                        )
                    )
    candidates.sort(key=lambda c: -c[0])
    choice = "retained" if m else "unknown"
    if not m and candidates:
        best, name, b, u, h = candidates[0]
        rival = max(
            (s for s, _, z, _, y in candidates[1:] if z != b or f1(y, h, 0.07) < 0.55),
            default=0,
        )
        if best >= 0.64 and best - rival >= 0.045:
            choice, m, t, a = name, b, u, h
    added = opening(t, a, m, x)
    if added is not None:
        t = np.r_[added, t]
        a = np.r_[added, a]
    grid = {"beats": t.tolist(), "downbeats": a.tolist()}
    bpm, mode = tempo(t, m or 4)
    return {
        "grid": grid,
        "meter": m,
        "choice": choice,
        "opening": added is not None,
        "bpm": bpm,
        "mode": mode,
        "qualified": len(candidates),
    }


def edits(grid, meter, bpm):
    _, loops = schedule(grid, meter)
    for edit in loops:
        edit["grid_frames"] = round(8 * meter * 60 * SR / bpm)
    return bpm, loops
