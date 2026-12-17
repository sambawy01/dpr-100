"""Run privately after both producer forms have been locked. Never alter the rankings."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from scipy.stats import spearmanr
from beta51.ratings import evaluate
from beta54.report import read, write, require


def validate(rows, tracks):
    lookup = {r["sha"]: r for r in tracks}
    primary = [r for r in rows if int(r["repeat"]) == 0]
    require(
        len(primary) == 42 and len({r["sha"] for r in primary}) == 21, "pilot coverage"
    )
    report = []
    for seat in ["Ali", "Producer"]:
        panel = [r for r in primary if r["seat"] == seat]
        require(len(panel) == len({r["sha"] for r in panel}) == 21, "seat")
        for exclude in (0, 1):
            a = [r for r in panel if not exclude or not int(r["recognized"])]
            # Endpoint is time restricted to 300 seconds. No extrapolation beyond the cap.
            y = np.array([float(r["repair"]) for r in a])
            for metric in ["cuts", "beta53", "beta54"]:
                x = np.array([float(lookup[r["sha"]][metric]) for r in a])
                ok = len(a) >= 6 and np.ptp(x) > 0 and np.ptp(y) > 0
                corr = float(spearmanr(x, y).statistic) if ok else None
                predictions = []
                if ok:
                    for i in range(len(x)):
                        keep = np.arange(len(x)) != i
                        design = np.column_stack([np.ones(len(x)), x])
                        coeff = np.linalg.lstsq(design[keep], y[keep], rcond=None)[0]
                        predictions.append(np.clip(design[i] @ coeff, 0, 300))
                report.append(
                    dict(
                        seat=seat,
                        exclude_recognized=exclude,
                        metric=metric,
                        n=len(a),
                        unfinished=sum(int(r["unfinished"]) for r in a),
                        rho=corr,
                        loo_mae_seconds=float(np.mean(abs(y - predictions)))
                        if ok
                        else None,
                    )
                )
    return report


def run(key, ali, producer, tracks, out):
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "decoded.csv"
        evaluate(key, ali, producer, path)
        write(out, validate(read(path), read(tracks)))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
