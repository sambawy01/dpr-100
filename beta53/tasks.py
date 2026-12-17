"""Edits on the verified JUCE return, in chronological source windows."""

import json, subprocess, sys, time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import dawdreamer as daw
import numpy as np
from scipy.signal import resample_poly
from beta53.full import SR, require, sha, render, row, seam


def effect(test, x, y):
    y = np.ascontiguousarray(y)
    require(
        y.ndim == 2 and y.shape[1] == 2 and len(y) > SR and np.isfinite(y).all(), test
    )
    rms = lambda a: float(np.sqrt(np.mean(a * a)))
    return row(
        test,
        frames=len(y),
        pcm=sha(y),
        peak=float(np.max(abs(y))),
        rms=rms(y),
        input_rms=rms(x),
        difference_rms=rms(y - x) if y.shape == x.shape else None,
    )


def warp(x, tempo, pitch):
    # Use stereo-linked Rubber Band on the 2 s centre window.
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-f",
        "f32le",
        "-ar",
        str(SR),
        "-ac",
        "2",
        "-i",
        "-",
        "-af",
        f"rubberband=tempo={tempo}:pitch={pitch}:channels=together:pitchq=quality:transients=smooth",
        "-f",
        "f32le",
        "-",
    ]
    return render(
        np.frombuffer(subprocess.check_output(cmd, input=x.tobytes()), "<f4").reshape(
            -1, 2
        )
    )


def compressor(x, ratio):
    eng = daw.RenderEngine(SR, 512)
    player = eng.make_playback_processor("src", x.T.copy())
    comp = eng.make_compressor_processor("bus", -18.0, ratio, 10.0, 120.0)
    eng.load_graph([(player, []), (comp, ["src"])])
    eng.render((len(x) + 512) / SR)
    return eng.get_audio().T[: len(x)].copy()


def snap(x, start, d):
    t = np.asarray(d["proposal"]["grid"]["beats"])
    pts = np.rint(t * SR).astype(int) - start
    inner = pts[(pts > SR // 4) & (pts < len(x) - SR // 4)]
    if len(t) < 2 or not len(inner):
        return dict(test="snap", status="no_grid")
    p = 60 * SR / d["bpm"]
    pos = int(inner[np.argmin(abs(inner - SR))])
    origin = int(pts[0])
    target = round(origin + round((pos - origin) / p) * p)
    shift = target - pos
    r = row(
        "snap",
        before=abs(shift) * 1000 / SR,
        after=abs(shift) * 1000 / SR,
        limit=35,
        shift=shift,
    )
    if r["before"] > 35 and 0 <= target < len(x):
        t0 = time.perf_counter()
        z = np.zeros_like(x)
        if shift > 0:
            z[shift:] = x[:-shift]
        else:
            z[:shift] = x[-shift:]
        y = render(z)
        require(np.array_equal(y[target], x[pos]), "placement")
        r.update(
            action="slip_clip",
            after=0,
            render_sha=sha(y),
            repair_ms=(time.perf_counter() - t0) * 1000,
        )
    return r


def run(job):
    key, d, stage, out = job
    data = json.loads((stage / (key + ".json")).read_text())
    a, b, c = np.load(stage / (key + ".npy"))
    rows = data["rows"]
    for name, tempo, semitones in [
        ("slow", 0.9, 0),
        ("fast", 1.1, 0),
        ("down", 1, -2),
        ("up", 1, 2),
    ]:
        y = warp(b, tempo, 2 ** (semitones / 12))
        rows.append(
            dict(
                effect(name, b, y),
                duration_error_ms=(len(y) - len(b) / tempo) * 1000 / SR,
            )
        )
    for ratio in (2, 6):
        rows.append(effect("compress" + str(ratio), b, compressor(b, ratio)))
    for name, left, right in [("skip", a, c), ("back", c, b), ("repeat", b, b)]:
        rows.append(seam(name, left, right))
    for i, x in enumerate((a, b, c)):
        rows.append(seam("trim" + str(i), np.zeros_like(x), x))
    rows.append(snap(b, data["starts"][1], d))
    y = resample_poly(resample_poly(b, 160, 147, axis=0), 147, 160, axis=0)
    rows.append(effect("src48", b, render(y[: len(b)])))
    for name in ["stem_bus", "stem_sum", "stem_gain"]:
        rows.append(dict(test=name, status="no_native_set"))
    require(len(rows) == len({r["test"] for r in rows}) == 29, "tasks")
    (out / (key + ".json")).write_text(json.dumps(data, allow_nan=False))
    return key


if __name__ == "__main__":
    stage, out = map(Path, sys.argv[1:])
    out.mkdir(exist_ok=True)
    panel = json.loads(Path("beta51/results/events.json").read_text())
    require(
        all((stage / (k + ext)).is_file() for k in panel for ext in [".json", ".npy"]),
        "incomplete stage",
    )
    with ProcessPoolExecutor(3) as pool:

        def ready():
            for k, d in panel.items():
                if (stage / (k + ".json")).exists():
                    yield k, d, stage, out

        for i, k in enumerate(pool.map(run, list(ready())), 1):
            print(i, k[:8], flush=True)
