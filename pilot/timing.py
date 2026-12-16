"""Fixed-grid diagnostics for independently indexed beats in constant-tempo music."""
import numpy as np


def return_error_ms(times, indices, bpm, return_beat, window=4):
    """Signed median residual step. Never round timestamps onto the nearest beat."""
    t, k = np.asarray(times, dtype=float), np.asarray(indices, dtype=float)
    if (t.ndim != 1 or t.shape != k.shape or not np.all(np.isfinite(t))
            or not np.all(np.isfinite(k)) or np.any(k != np.floor(k))
            or np.any(np.diff(t) <= 0) or np.any(np.diff(k) <= 0)
            or not np.isfinite(bpm) or bpm <= 0 or window < 1):
        raise ValueError('invalid grid or observations')
    split = np.searchsorted(k, return_beat)
    if split < window or len(k) - split < window or k[split] != return_beat:
        raise ValueError('insufficient evidence for return')
    errors = 1000 * (t - k * 60 / bpm)
    return float(np.median(errors[split:split+window]) - np.median(errors[split-window:split]))
