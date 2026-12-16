#!/usr/bin/env python3
"""VOXA DPR-100 Leaderboard Aggregator & Validator.

Reads every JSON scorecard in scorecards/, validates schema and bounds,
recomputes aggregate statistics (mean, SD, 95% CI, 5-pillar means,
BPM/Key/clip rates, 6-genre matrices, and pairwise two-sided Welch t-tests),
and writes v23_multigenre_stats.json + leaderboard.json.
"""
from __future__ import annotations

import datetime
import glob
import json
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
SCORECARDS_DIR = os.path.join(HERE, "scorecards")

MODEL_NAMES = {
    "elevenlabs_v25": "ElevenLabs music_v2_5",
    "ace_xl": "ACE-Step 1.5 XL-Turbo (4B)",
    "yue2_3b": "YuE2-3B (Symbolic ABC)",
    "lyria_4": "Google Lyria 4",
    "lyria_35": "Google Lyria 3.5",
    "suno_61": "Suno 6.1",
    "minimax_music3": "MiniMax-Music 3",
    "heartmula_3b": "HeartMuLa-oss-3B",
    "diffrhythm_2": "DiffRhythm 2",
    "suno_v45": "Suno v4.5",
    "suno_v5": "Suno v5",
    "udio_v15": "Udio v1.5",
    "stable_audio_3": "Stable Audio 3",
}

REQUIRED_FIELDS = (
    "dpr100_score",
    "p1_total",
    "p2_total",
    "p3_total",
    "p4_total",
    "p5_total",
    "raw_bpm",
    "target_bpm",
    "true_peak_dbtp",
)

# Two-sided 95% Student-t critical values by df (exact up to 30, normal above)
T_CRIT_95 = {
    1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365,
    8: 2.306, 9: 2.262, 10: 2.228, 11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145,
    15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086,
    25: 2.060, 30: 2.042,
}


def t_crit_95(df: int) -> float:
    if df <= 0:
        return 1.96
    if df in T_CRIT_95:
        return T_CRIT_95[df]
    if df < 25:
        return 2.07
    if df < 30:
        return 2.05
    return 1.96


def mean(xs: list[float]) -> float:
    return sum(xs) / len(xs) if xs else 0.0


def sd(xs: list[float]) -> float:
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def welch_t(a: list[float], b: list[float]) -> tuple[float, float, float]:
    """Return (delta, t_stat, approx_two_sided_p) for two-sided Welch t-test."""
    na, nb = len(a), len(b)
    if na < 2 or nb < 2:
        return (round(mean(a) - mean(b), 2), 0.0, 1.0)
    ma, mb = mean(a), mean(b)
    va, vb = sd(a) ** 2, sd(b) ** 2
    se = math.sqrt(va / na + vb / nb)
    if se == 0:
        return (round(ma - mb, 2), 0.0, 1.0)
    t_val = (ma - mb) / se
    # Normal-tail approximation with df correction (exact via scipy if installed)
    try:
        from scipy import stats as sp_stats  # type: ignore
        _, p_val = sp_stats.ttest_ind(a, b, equal_var=False)
        p_val = float(p_val)
    except Exception:
        p_val = math.erfc(abs(t_val) / math.sqrt(2.0))
    return (round(ma - mb, 2), round(t_val, 3), round(p_val, 5))


def load_and_validate() -> list[dict]:
    paths = sorted(glob.glob(os.path.join(SCORECARDS_DIR, "*.json")))
    if not paths:
        raise SystemExit("No scorecard JSON files found in scorecards/")
    rows = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        for req in REQUIRED_FIELDS:
            if req not in d:
                raise SystemExit(f"Invalid scorecard {os.path.basename(p)}: missing {req}")
        score = float(d["dpr100_score"])
        if not (0.0 <= score <= 100.0):
            raise SystemExit(f"Invalid scorecard {os.path.basename(p)}: dpr100_score={score}")
        base = os.path.basename(p).replace(".json", "")
        parts = base.split("__")
        d.setdefault("genre_id", parts[0] if len(parts) >= 3 else "custom")
        d.setdefault("model_id", parts[1] if len(parts) >= 3 else "custom")
        d.setdefault("take", int(parts[2].lstrip("t")) if len(parts) >= 3 and parts[2].lstrip("t").isdigit() else 1)
        d["_id"] = base
        rows.append(d)
    return rows


def aggregate(rows: list[dict]) -> tuple[dict, list[dict]]:
    by_model: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_model[r["model_id"]].append(r)

    models_out = []
    for mid, mrows in by_model.items():
        n = len(mrows)
        conds = [float(r["dpr100_score"]) for r in mrows]
        kagns = [float(r.get("dpr100_key_agnostic", r["dpr100_score"])) for r in mrows]
        cond_sd = sd(conds)
        kagn_sd = sd(kagns)
        tc = t_crit_95(n - 1)
        cond_ci = tc * cond_sd / math.sqrt(n) if n > 1 else 0.0
        kagn_ci = tc * kagn_sd / math.sqrt(n) if n > 1 else 0.0

        bpm_hits = sum(
            1 for r in mrows
            if r.get("target_bpm") and abs(float(r["raw_bpm"]) - float(r["target_bpm"])) / float(r["target_bpm"]) <= 0.015
        )
        exact_key_hits = sum(
            1 for r in mrows
            if (r.get("detected_key") or "").strip().lower() == (r.get("target_key") or "").strip().lower()
        )
        rel_key_hits = sum(1 for r in mrows if int(r.get("shared_scale_tones") or 0) == 7)
        clip_hits = sum(1 for r in mrows if float(r.get("true_peak_dbtp", -1.0)) > 0.1)

        by_genre: dict[str, list[dict]] = defaultdict(list)
        for r in mrows:
            by_genre[r["genre_id"]].append(r)
        genre_cond = {g: round(mean([float(x["dpr100_score"]) for x in rs]), 2) for g, rs in sorted(by_genre.items())}
        genre_kagn = {g: round(mean([float(x.get("dpr100_key_agnostic", x["dpr100_score"])) for x in rs]), 2) for g, rs in sorted(by_genre.items())}

        models_out.append({
            "model_id": mid,
            "model": MODEL_NAMES.get(mid, mid),
            "n": n,
            "cond_mean": round(mean(conds), 2),
            "cond_sd": round(cond_sd, 2),
            "cond_ci95": round(cond_ci, 2),
            "cond_best": round(max(conds), 2),
            "kagn_mean": round(mean(kagns), 2),
            "kagn_sd": round(kagn_sd, 2),
            "kagn_ci95": round(kagn_ci, 2),
            "kagn_best": round(max(kagns), 2),
            "p1": round(mean([float(r["p1_total"]) for r in mrows]), 2),
            "p2": round(mean([float(r["p2_total"]) for r in mrows]), 2),
            "p3": round(mean([float(r["p3_total"]) for r in mrows]), 2),
            "p4": round(mean([float(r["p4_total"]) for r in mrows]), 2),
            "p5": round(mean([float(r["p5_total"]) for r in mrows]), 2),
            "exact_key_hits": exact_key_hits,
            "rel_key_hits": rel_key_hits,
            "bpm_hits": bpm_hits,
            "clip_hits": clip_hits,
            "mean_allan": round(mean([float(r.get("allan_dev_bpm", 0.0)) for r in mrows]), 2),
            "mean_pq": round(mean([float(r.get("aes_pq", 0.0)) for r in mrows]), 2),
            "genre_cond": genre_cond,
            "genre_kagn": genre_kagn,
        })

    models_out.sort(key=lambda m: m["cond_mean"], reverse=True)

    welch = []
    for i in range(len(models_out)):
        for j in range(i + 1, len(models_out)):
            a_id, b_id = models_out[i]["model_id"], models_out[j]["model_id"]
            a_c = [float(r["dpr100_score"]) for r in by_model[a_id]]
            b_c = [float(r["dpr100_score"]) for r in by_model[b_id]]
            a_k = [float(r.get("dpr100_key_agnostic", r["dpr100_score"])) for r in by_model[a_id]]
            b_k = [float(r.get("dpr100_key_agnostic", r["dpr100_score"])) for r in by_model[b_id]]
            cd, ct, cp = welch_t(a_c, b_c)
            kd, kt, kp = welch_t(a_k, b_k)
            welch.append({
                "a": a_id, "b": b_id,
                "cond_delta": cd, "cond_t": ct, "cond_p": cp,
                "kagn_delta": kd, "kagn_t": kt, "kagn_p": kp,
            })

    compact_rows = []
    for r in rows:
        compact_rows.append({
            "id": r["_id"],
            "genre_id": r["genre_id"],
            "model_id": r["model_id"],
            "take": r["take"],
            "cond": round(float(r["dpr100_score"]), 2),
            "kagn": round(float(r.get("dpr100_key_agnostic", r["dpr100_score"])), 2),
            "grade": (r.get("grade") or "?").split()[0],
            "p1": round(float(r["p1_total"]), 2),
            "p2": round(float(r["p2_total"]), 2),
            "p3": round(float(r["p3_total"]), 2),
            "p4": round(float(r["p4_total"]), 2),
            "p5": round(float(r["p5_total"]), 2),
            "target_bpm": r.get("target_bpm"),
            "meas_bpm": round(float(r["raw_bpm"]), 1),
            "allan": round(float(r.get("allan_dev_bpm", 0.0)), 2),
            "target_key": r.get("target_key"),
            "meas_key": r.get("detected_key"),
            "shared_tones": r.get("shared_scale_tones"),
            "purity": round(float(r.get("diatonic_purity_pct", 0.0)), 1),
            "true_peak": round(float(r.get("true_peak_dbtp", 0.0)), 2),
            "lufs": round(float(r.get("integrated_lufs", 0.0)), 1),
            "pq": round(float(r.get("aes_pq", 0.0)), 2),
        })

    stats_doc = {"models": models_out, "welch": welch}
    return stats_doc, compact_rows


def main() -> None:
    rows = load_and_validate()
    stats_doc, compact_rows = aggregate(rows)
    genres = sorted({r["genre_id"] for r in rows})
    with open(os.path.join(HERE, "v23_multigenre_stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats_doc, f, indent=2)
    leaderboard = {
        "version": "v2.3",
        "updated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_songs": len(compact_rows),
        "genres": len(genres),
        "repo_url": "https://github.com/sambawy01/dpr-100",
        "stats": stats_doc,
        "rows": compact_rows,
    }
    with open(os.path.join(HERE, "leaderboard.json"), "w", encoding="utf-8") as f:
        json.dump(leaderboard, f, separators=(",", ":"))
    print(f"OK: validated {len(compact_rows)} scorecards across {len(stats_doc['models'])} models and {len(genres)} genres.")
    for idx, m in enumerate(stats_doc["models"], 1):
        print(f"  #{idx} {m['model']:30s} Cond={m['cond_mean']:5.2f}±{m['cond_ci95']:.2f}  KAg={m['kagn_mean']:5.2f}±{m['kagn_ci95']:.2f}  N={m['n']}")


if __name__ == "__main__":
    main()
