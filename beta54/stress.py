"""Additional simulated tracker errors. No model inference and no scores."""

from pathlib import Path
import numpy as np
from beta54.pulse import upper, propose, f1
from beta53.report import write


def run():
    result = []
    rng = np.random.default_rng(54013)
    for tempo in [94, 119, 143, 167]:
        for meter in [3, 4]:
            for pickup in [0, 1, 2]:
                for bass in [0, 0.45]:
                    p = 60 / tempo
                    t = 0.23 + p * np.arange(64)
                    target = t[pickup::meter]
                    x = np.zeros(round((t[-1] + p) * 6000))
                    u = np.arange(900) / 6000
                    for i, b in enumerate(t):
                        at = round(b * 6000)
                        lead = 0.18 if i % meter == pickup else 0.10
                        x[at : at + len(u)] += lead * np.exp(-19 * u) * (
                            np.sin(2 * np.pi * 271 * u) + 0.4 * rng.normal(size=len(u))
                        ) + 0.12 * np.exp(-24 * u) * np.sin(2 * np.pi * 61 * u)
                        at = round((b + p / 2) * 6000)
                        x[at : at + len(u)] += (
                            bass * np.sin(2 * np.pi * 78 * u) * np.exp(-21 * u)
                        )
                    power = upper(x)
                    for kind, proposal in [
                        ("correct", t),
                        ("offbeat", t + p * 0.5),
                        ("double", np.sort(np.r_[t, t + p * 0.5])),
                    ]:
                        a = proposal + rng.normal(0, 0.008, len(proposal))
                        b = proposal + rng.normal(0, 0.012, len(proposal))
                        d = propose(power, [a, b], [[], []])
                        result.append(
                            dict(
                                tempo=tempo,
                                meter=meter,
                                pickup=pickup,
                                bass=bass,
                                case=kind,
                                mode=d["decision"],
                                before=f1(a, t, 0.07),
                                beat=f1(d["beats"], t, 0.07),
                                bar=f1(d["downbeats"], target, 0.07),
                            )
                        )
    write(Path("beta54/results/stress.csv"), result)


if __name__ == "__main__":
    run()
