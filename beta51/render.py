import numpy as np

from beta5.engine import SR, bounce, render, reopen, require, sha, wave

from .grid import edits as plan


def run(writer, x, key, events, meter, bpm, host=True):
    bpm, edits = plan(events, meter, bpm)
    session = {
        "input_sha256": key,
        "frames": len(x),
        "rate": SR,
        "meter": meter or 4,
        "meter_known": bool(meter),
        "tempo_known": len(events["beats"]) >= 2,
        "loops": edits,
    }
    originals = {"Full mix": wave(x)}
    project = writer("DPR Beta 5.1", bpm, originals, audit=session)
    (y,) = reopen(project, session, bpm, originals)
    if host:
        y = render(y)
    require(np.array_equal(x, y), "return")
    loops = [bounce(y, e, host) for e in edits]
    return {
        "sha": key,
        "seconds": len(y) / SR,
        "bpm": bpm,
        "meter": meter,
        "pcm_sha": sha(y),
        "first_anchor": next(iter(events["downbeats"]), None),
        "loops": loops,
    }
