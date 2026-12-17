import numpy as np, json, gzip, sys, subprocess, hashlib
from pathlib import Path
from beta54.pulse import upper, propose, resample_poly, f1
from beta4gpu.probes import examples
from beta53.report import write, require
from beta2.replay import jobs
from beta3.ensemble import fuse
from beta4.grid import resolve
from alpha2.clock import analyze, DT
from beta2.adaptive import score


def audit(root, gpu, out):
    require(
        hashlib.sha256(gpu.read_bytes()).hexdigest()
        == "2728a922446f490df11534c922f6756610831af28ae8eeed65a87f1d40463c27",
        "GPU digest",
    )
    rows = [json.loads(line) for line in gzip.open(gpu)]
    db = {r.get("label", r.get("sha")): r for r in rows[1:-1]}
    require(len(rows) == 299 and len(db) == 297, "GPU coverage")

    def detect(x, r):
        return propose(
            upper(x), [r["large"], r["independent"]], [r["down"], r["independent_down"]]
        )

    lab = []
    for label, x, t, b in examples():
        r = db[label]
        g = detect(resample_poly(x, 20, 147), r)
        lab.append(
            dict(
                label=label,
                mode=g["decision"],
                beat0=f1(t, r["large"], 0.07),
                beat=f1(t, g["beats"], 0.07),
                bar0=f1(b, r["down"], 0.07),
                bar=f1(b, g["downbeats"], 0.07),
            )
        )
    write(out / "probes.csv", lab)
    saved = json.loads(Path("beta51/results/events.json").read_text())
    outrows = []
    for path, key, *_ in jobs(root):
        x = np.frombuffer(
            subprocess.check_output(
                [
                    "ffmpeg",
                    "-nostdin",
                    "-v",
                    "error",
                    "-threads",
                    "1",
                    "-i",
                    str(path),
                    "-ar",
                    "6000",
                    "-ac",
                    "1",
                    "-f",
                    "f32le",
                    "-",
                ]
            ),
            "<f4",
        )
        r = db[key]
        cand = detect(x, r)
        base = json.loads((root / "b3raw" / (key + ".json")).read_text())
        raw = fuse(r["large"], base)
        t, ph, bar = resolve(
            raw["events"], *np.load(root / "b4raw" / (key + ".npy")), r["down"]
        )
        og = saved[key]["proposal"]["grid"]
        z = np.interp(
            np.arange(0, base["seconds"], DT) * 100,
            np.arange(len(base["flux"])),
            base["flux"],
        )

        def clock(t, b):
            if len(t) < 24:
                return {}
            c = analyze(t, b, z, base["seconds"])
            d = score(t, c)
            return {
                k: d[k]
                for k in [
                    "adaptive",
                    "fixed",
                    "decision",
                    "abrupt",
                    "support",
                    "spread",
                    "local_p90",
                ]
            }

        outrows.append(
            dict(
                sha=key,
                mode=cand["decision"],
                beat_f1=f1(og["beats"], cand["beats"], 0.07),
                bar_f1=f1(og["downbeats"], cand["downbeats"], 0.07),
                anchors=len(cand["downbeats"]),
                gpu_f1=f1(og["beats"], t, 0.07),
                old=clock(og["beats"], og["downbeats"]),
                gpu=clock(t, bar["anchors"]),
                new=clock(cand["beats"], cand["downbeats"]),
            )
        )
        if len(outrows) % 10 == 0:
            print(len(outrows), flush=True)
    (out / "timing.json").write_text(
        json.dumps(outrows, allow_nan=False, default=float)
    )


if __name__ == "__main__":
    audit(*map(Path, sys.argv[1:]))
