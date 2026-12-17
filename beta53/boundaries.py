"""Paired control for join trigger on the same 603 windows."""

import sys
from pathlib import Path
import numpy as np
from beta53.full import seam, SR
from beta53.report import write, require


def controls(stage, out):
    result = []
    files = sorted(stage.glob("*.npy"))
    require(len(files) == 201, "stage")
    for f in files:
        for i, x in enumerate(np.load(f)):
            a, b = x[SR - 4410 : SR], x[SR : SR + 4410]
            clean = seam("clean", a, b)
            # Increase the step by 0.05 full-scale in the direction of the natural step.
            step = np.where(b[0] >= a[-1], 0.05, -0.05).astype("f")
            bad = seam("injected", a, b + step)
            result.append(
                dict(
                    sha=f.stem,
                    window=i,
                    clean_ratio=clean["before"],
                    injected_ratio=bad["before"],
                    clean_trigger=int("action" in clean),
                    step_trigger=int("action" in bad),
                )
            )
    write(out, result)


if __name__ == "__main__":
    controls(*map(Path, sys.argv[1:]))
