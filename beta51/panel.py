import csv
import io
import secrets
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
import soundfile as sf

from beta2.replay import jobs, verify
from beta4.panel import select
from beta5.engine import require
from beta5.run import panel

FIELDS = [
    "order",
    "code",
    "first_bar_s",
    "beat1_s",
    "beat2_s",
    "beat_conf",
    "bar1_s",
    "bar2_s",
    "meter",
    "bar_conf",
    "ready",
    "repair_seconds",
    "unfinished",
    "recognized",
    "notes",
]


def build(root, out):
    out.mkdir(mode=0o700)
    rows = panel()
    ai = {r["track"]: r["sha"] for r in rows if "model" in r}
    rng = secrets.SystemRandom()
    pool = [ai[k] for k in select(rows[:162])]
    for status, n in [(True, 2), (False, 1)]:
        pool += rng.sample(
            [r["sha"] for r in rows[162:] if (r["source"] == "unknown") == status], n
        )
    files = {k: p for p, k, *_ in jobs(root)}
    repeats = rng.sample(pool, 3)
    key = []
    for seat in ["Ali", "Producer"]:
        order = [k for k in pool if k not in repeats]
        rng.shuffle(order)
        for k in repeats:
            order.insert(rng.randrange(6), k)
        for k in repeats:
            order.insert(rng.randrange(16, len(order) + 1), k)
        form = io.StringIO()
        writer = csv.writer(form)
        writer.writerow(FIELDS)
        target = out / (seat + ".zip")
        with zipfile.ZipFile(target, "x") as z:
            for i, k in enumerate(order, 1):
                code = secrets.token_hex(6)
                key.append([seat, i, code, k, int(k in order[: i - 1])])
                writer.writerow([i, code] + [""] * (len(FIELDS) - 2))
                verify(files[k], k)
                raw = subprocess.check_output(
                    [
                        "ffmpeg",
                        "-nostdin",
                        "-v",
                        "error",
                        "-i",
                        str(files[k]),
                        "-ac",
                        "2",
                        "-ar",
                        "44100",
                        "-f",
                        "f32le",
                        "-",
                    ]
                )
                x = np.frombuffer(raw, "<f4").reshape(-1, 2) * 0.5
                require(np.max(abs(x)) < 1, "overload")
                b = io.BytesIO()
                sf.write(b, x, 44100, format="FLAC", subtype="PCM_24")
                b.seek(0)
                y, sr = sf.read(b, dtype="float32")
                require(
                    sr == 44100 and y.shape == x.shape and np.max(abs(y - x)) < 2e-7,
                    "panel audio",
                )
                z.writestr(zipfile.ZipInfo(code + ".flac"), b.getvalue())
            z.writestr("ratings.csv", form.getvalue())
            z.writestr("setup.txt", "DAW and version\nMonitoring\nExperience\n")
            z.write("beta51/session.md", "Start here.md")
        with zipfile.ZipFile(target) as z:
            crc = [item.CRC for item in z.infolist() if item.filename.endswith(".flac")]
            require(
                z.testzip() is None and len(crc) == 24 and len(set(crc)) == 21,
                "package",
            )
        print(seat, target.stat().st_size, flush=True)
    with (out / "PRIVATE.csv").open("x") as f:
        w = csv.writer(f)
        w.writerow(["seat", "order", "code", "sha", "repeat"])
        w.writerows(key)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
