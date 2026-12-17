"""Two-sided whitened step detector. Separate thresholds for local and background texture."""

import numpy as np
from beta53.full import render, fix


def classify(a, b):
    # Predict the single unknown increment from each side, using stereo pooled AR.
    def side(x):
        d = np.diff(x.astype(float), axis=0)
        h = np.lib.stride_tricks.sliding_window_view(d, 9, axis=0).reshape(-1, 9)
        X, y = h[:, :8], h[:, 8]
        coef = np.linalg.solve(X.T @ X + 1e-6 * np.eye(8), X.T @ y)
        err = (y - X @ coef).reshape(-1, 2)
        return d[-8:].T @ coef, np.mean(err[-128:] ** 2), np.mean(err**2)

    f, s, l = side(a[-4410:])
    r, u, v = side(b[:4410][::-1])
    # combine scales to avoid flagging continuous attacks over a quiet bed
    scale = max(0.001, float(np.sqrt(0.4 * (s + u) + 0.1 * (l + v))))
    step = np.max(abs(b[0] - a[-1] - (f - r) * 0.5))
    return float(step / scale)


LIMIT = 3.5


def seam(test, a, b):
    k = len(a)
    x = render(np.concatenate([a, b]))

    def fade(z):
        y = z.copy()
        r = np.sin(np.linspace(np.pi / 2, 0, 220))[:, None] ** 2
        y[k - 220 : k] *= r
        y[k : k + 220] *= r[::-1]
        return y

    return dict(
        fix(test, x, lambda z: classify(z[:k], z[k:]), LIMIT, "cosine_fades", fade),
        join_frame=k,
    )
