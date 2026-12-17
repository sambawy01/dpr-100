"""Full length stage. Run from DPR root with Forge on PYTHONPATH."""

import json, subprocess, time, sys, io
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import soundfile as sf
from beta51.run import jobs, verify
from beta51.grid import edits
from beta5.engine import SR, render, reopen, require, sha, wave
from music import build_dawproject_bytes


def row(test, **data):
    return dict(test=test, status="ok", **data)


def fix(test, x, metric, limit, action, change):
    before = float(metric(x))
    after = before
    start = time.perf_counter()
    meta = {}
    if before > limit:
        y = render(change(x))
        require(y.shape == x.shape and np.isfinite(y).all(), "repair")
        after = float(metric(y))
        meta = dict(
            action=action,
            render_sha=sha(y),
            repair_ms=1000 * (time.perf_counter() - start),
        )
    return row(test, before=before, after=after, limit=limit, **meta)


def seam(test, a, b):
    k = len(a)
    x = render(np.concatenate([a, b]))
    # Scale step relative to local first differences over 100 ms either side.
    local = np.concatenate([np.diff(a[-4410:], axis=0), np.diff(b[:4410], axis=0)])
    scale = max(0.001, float(np.percentile(abs(local), 99)))

    def fade(z):
        y = z.copy()
        r = np.linspace(1, 0, 220)[:, None]
        y[k - 220 : k] *= r
        y[k : k + 220] *= r[::-1]
        return y

    return dict(
        fix(
            test,
            x,
            lambda z: np.max(abs(z[k] - z[k - 1])) / scale,
            1,
            "paired_5ms_fades",
            fade,
        ),
        join_frame=k,
        scale=scale,
    )


def job(args):
    path, key, d, out = args
    verify(path, key)
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-threads",
            "1",
            "-i",
            str(path),
            "-ac",
            "2",
            "-ar",
            str(SR),
            "-f",
            "f32le",
            "-",
        ]
    )
    x = np.frombuffer(raw, "<f4").reshape(-1, 2)
    require(sha(x) == d["pcm_sha"], "baseline PCM")
    rows = [row("import", frames=len(x), pcm=sha(x))]
    g = d["proposal"]["grid"]
    m = d["meter"]
    bpm, loops = edits(g, m, d["bpm"])
    session = dict(
        input_sha256=key,
        frames=len(x),
        rate=SR,
        meter=m or 4,
        meter_known=bool(m),
        tempo_known=len(g["beats"]) >= 2,
        loops=loops,
    )
    src = {"Full mix": wave(x)}
    project = build_dawproject_bytes("DPR Beta 5.3", bpm, src, audit=session)
    (y,) = reopen(project, session, bpm, src)
    require(np.array_equal(x, y), "Forge")
    rows.append(row("forge", pcm=sha(y)))
    del project, src
    z = render(y)
    require(np.array_equal(x, z), "host")
    del y
    rows.append(row("host", pcm=sha(z)))
    t = np.array(g["beats"])
    if len(t) > 1:
        err = t - t[0] - np.arange(len(t)) * 60 / bpm
        rows.append(
            row(
                "grid",
                bpm=bpm,
                p90_ms=float(np.percentile(abs(err), 90) * 1000),
                beats=len(t),
            )
        )
    else:
        rows.append(dict(test="grid", status="no_grid"))
    for i, test in enumerate(["loop_first", "loop_middle", "loop_last"]):
        if i >= len(loops):
            rows.append(dict(test=test, status="no_span"))
            continue
        e = loops[i]
        clip = z[e["start"] : e["end"]]
        rows.append(dict(seam(test, clip, clip), **e))
    mid = (z[:, 0] + z[:, 1]) * 0.5
    rows.append(
        row("mono", power_ratio=float(np.mean(mid**2) / max(np.mean(z**2), 1e-12)))
    )
    peak = lambda a: np.max(abs(a))
    target = 10 ** (-1 / 20)
    rows.append(
        fix(
            "headroom",
            z,
            peak,
            target,
            "gain_to_minus1dB",
            lambda a: a * (target * 0.999999 / peak(a)),
        )
    )
    mean = lambda a: a.mean(axis=0, dtype=np.float64)
    rows.append(
        fix(
            "offset",
            z,
            lambda a: max(abs(mean(a))),
            0.001,
            "remove_dc",
            lambda a: a - mean(a).astype("f"),
        )
    )
    for bits in [24, 16]:
        buf = io.BytesIO()
        sf.write(buf, z, SR, format="WAV", subtype="PCM_" + str(bits))
        buf.seek(0)
        a, s = sf.read(buf, dtype="float32")
        require(s == SR and a.shape == z.shape, "export")
        rows.append(
            row(
                "pcm" + str(bits),
                rms_error=float(np.sqrt(np.mean((z - a) ** 2))),
                pcm=sha(a),
            )
        )
    n = SR * 2
    starts = [int((len(z) - n) * f) for f in (0.25, 0.5, 0.75)]
    require(len(z) >= 3 * n, "length")
    np.save(out / (key + ".npy"), np.stack([z[i : i + n] for i in starts]))
    (out / (key + ".json")).write_text(
        json.dumps(dict(rows=rows, starts=starts), allow_nan=False)
    )
    return key


if __name__ == "__main__":
    root, out = map(Path, sys.argv[1:])
    out.mkdir(exist_ok=True)
    data = json.loads(Path("beta51/results/events.json").read_text())
    batch = [(p, k, data[k], out) for p, k, *_ in jobs(root)]
    require(len(batch) == len(data) == 201, "inventory")
    with ProcessPoolExecutor(4) as pool:
        for i, key in enumerate(pool.map(job, batch), 1):
            print(i, key[:8], flush=True)
