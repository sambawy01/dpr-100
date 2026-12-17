"""Independent upper-band transient check. No score, model or true event labels as inputs."""

import numpy as np
from scipy.signal import butter, sosfilt, find_peaks, resample_poly
from scipy.ndimage import maximum_filter1d
from beta3.ensemble import f1, pairs
from beta4.grid import energy


def upper(x):
    y = sosfilt(butter(4, 160, btype="highpass", fs=6000, output="sos"), x)
    return (y[: len(y) // 60 * 60].reshape(-1, 60) ** 2).mean(1)


def propose(p, streams, downs):
    # Look for a salient attack train. Require support for both the pulse and bar period.
    floor = max(1e-12, 0.001 * np.percentile(p, 97))
    db = 10 * np.log10(p + floor)
    onset = np.maximum(0, db - np.r_[db[0], db[:-1]])
    peaks, _ = find_peaks(maximum_filter1d(onset, 3), height=3, distance=17)
    reference = np.array(streams[0])

    def result(t, b, reason, m=0):
        return dict(beats=list(t), downbeats=list(b), decision=reason, meter=m)

    candidates = [reference]
    if len(peaks) >= 18:
        # Keep the attack start, including soft envelopes after a short rise.
        t = peaks / 100
        q = energy(p, t, 0, 14)
        t = t[q > 0.08 * np.percentile(q, 85)]
        candidates.extend([t, t[::2], t[1::2]])
    if len(reference) >= 36:
        candidates.extend([reference[::2], reference[1::2]])
    choices = []
    for t in candidates:
        if len(t) < 18:
            continue
        dt = np.diff(t)
        period = np.median(dt)
        if not 0.29 <= period <= 1.05 or np.mean(abs(dt / period - 1) < 0.22) < 0.85:
            continue
        loud = 10 * np.log10(energy(p, t, -1, 15) + floor)
        mid = 10 * np.log10(energy(p, t[:-1] + dt * 0.5, -1, 15) + floor)
        lift = np.median(loud[:-1] - mid)
        if lift < 3:
            continue
        for m in [3, 4]:
            if len(t) < m * 6:
                continue
            for r in range(m):
                gaps = []
                for half in np.array_split(np.arange(len(t)), 2):
                    v = [np.median(loud[half[half % m == k]]) for k in range(m)]
                    gaps.append(v[r] - max(v[:r] + v[r + 1 :]))
                if min(gaps) < 1.5:
                    continue
                support = max(f1(t, s, 0.07) for s in streams)
                if support < 0.4 and min(gaps) < 2.5:
                    continue
                choices.append(
                    (min(gaps) + support + 0.1 * min(lift, 12), t, t[r::m], m)
                )
    if choices:
        choices.sort(key=lambda x: -x[0])
        best, t, b, m = choices[0]
        if all(best - q > 0.6 or f1(b, c, 0.07) > 0.8 for q, _, c, _ in choices[1:]):
            return result(t, b, "accent", m)
    if len(reference) >= 24 and len(downs) > 1 and f1(*downs[:2], 0.07) >= 0.65:
        i, _ = pairs(reference, downs[0], 0.07)
        if len(i) >= 6:
            for m in (3, 4):
                if np.mean(np.diff(i) == m) > 0.8:
                    return result(reference, reference[i], "neural", m)
    return result(reference, [], "abstain")
