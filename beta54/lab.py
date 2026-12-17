import numpy as np, sys
from pathlib import Path
from beta53.report import write, require
from beta54.boundary import classify, LIMIT
from beta53.full import SR


def audit(stage, out):
    files = sorted(stage.glob("*.npy"))
    require(len(files) == 201, "windows")
    rows = []
    for f in files:
        for i, x in enumerate(np.load(f)):
            a, b = x[SR - 4410 : SR], x[SR : SR + 4410]
            for j, amp in enumerate([0, 0.005, 0.01, 0.025, 0.05, 0.1, 0.2]):
                step = np.where(b[0] >= a[-1], amp, -amp).astype("f")
                for mode, change in [
                    ("outward", step),
                    (
                        "random",
                        np.random.default_rng(int(f.stem[:8], 16) + i)
                        .choice([-amp, amp], size=2)
                        .astype("f"),
                    ),
                ]:
                    if j == 0 and mode == "random":
                        continue
                    y = b + change
                    q = classify(a, y)
                    local = np.concatenate([np.diff(a, axis=0), np.diff(y, axis=0)])
                    old = np.max(abs(y[0] - a[-1])) > max(
                        0.001, float(np.percentile(abs(local), 99))
                    )
                    rows.append(
                        dict(
                            sha=f.stem,
                            window=i,
                            amp=amp,
                            mode=mode,
                            previous=int(old),
                            current=int(q > LIMIT),
                            ratio=q,
                        )
                    )
    write(out / "boundaries.csv", rows)


if __name__ == "__main__":
    audit(*map(Path, sys.argv[1:]))
