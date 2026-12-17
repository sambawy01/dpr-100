"""Private stereo comparator. No model identifier, music or metadata in public results."""

import sys, json, zipfile, tempfile, subprocess
from pathlib import Path
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from beta51.grid import tempo
from beta54.run import process
from beta5.engine import require, SR, sha


def one(args):
    archive, out, idx = args
    import essentia.standard as es

    out.mkdir(exist_ok=True)
    records = []
    with zipfile.ZipFile(archive) as z:
        for m in z.infolist()[idx : idx + 1]:
            if not m.filename.lower().endswith(".mp3") or Path(
                m.filename
            ).name.startswith("._"):
                continue
            require(m.file_size < 200000000, "size")
            with tempfile.TemporaryDirectory(dir=out) as tmp:
                p = Path(tmp) / "audio.mp3"
                buf = z.read(m)
                p.write_bytes(buf)
                k = sha(buf)
                flags = ["-protocol_whitelist", "file", "-format_whitelist", "mp3"]
                media = json.loads(
                    subprocess.check_output(
                        [
                            "ffprobe",
                            "-v",
                            "error",
                            *flags,
                            "-select_streams",
                            "a:0",
                            "-show_streams",
                            "-show_format",
                            "-of",
                            "json",
                            str(p),
                        ]
                    )
                )
                tags = {
                    k.lower(): v for k, v in media["format"].get("tags", {}).items()
                }
                s = media["streams"][0]
                require(s["codec_name"] == "mp3", "codec")
                raw = subprocess.check_output(
                    [
                        "ffmpeg",
                        "-nostdin",
                        "-xerror",
                        "-v",
                        "error",
                        *flags,
                        "-threads",
                        "1",
                        "-i",
                        str(p),
                        "-ac",
                        "2",
                        "-ar",
                        "44100",
                        "-f",
                        "f32le",
                        "-",
                    ]
                )
                pcm = sha(raw)
                x = np.frombuffer(raw, "<f4").reshape(-1, 2).mean(axis=1)
                del raw
                bpm, t, c, *_ = es.RhythmExtractor2013(method="multifeature")(x)
                grid = dict(beats=t.tolist(), downbeats=[])
                d = dict(
                    pcm_sha=pcm,
                    proposal=dict(grid=grid),
                    meter=0,
                    bpm=tempo(t.astype(float), 4)[0],
                )
                if not (out / (k + ".json")).exists():
                    process((p, k, d, out))
                records.append(
                    dict(
                        sha=k,
                        pcm=pcm,
                        seconds=len(x) / SR,
                        genre=tags.get("genre", "unknown"),
                        rate=int(s["sample_rate"]),
                        bitrate=int(s["bit_rate"]),
                        bpm=float(bpm),
                        confidence=float(c),
                    )
                )
    return records[0] if records else None


def collect(archive, out, first=0):
    out.mkdir(exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        n = len(z.infolist())
    records = []
    with ProcessPoolExecutor(2) as pool:
        for row in pool.map(one, [(archive, out, i) for i in range(first, n)]):
            if row:
                records.append(row)
                print(len(records), flush=True)
                (out / "catalog.json").write_text(json.dumps(records, allow_nan=False))
    require(len(set(r["pcm"] for r in records)) == len(records), "duplicate audio")


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:]))
