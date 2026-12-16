# VOXA DPR-100 — DAW Production Readiness Benchmark (`v2.3`)

**DPR-100** is VOXA Audio Lab's open-source audio metrology benchmark for measuring whether AI-generated music is genuinely **DAW-production ready** — beat-locked, harmonically consistent, structurally coherent, free of True-Peak clipping, and multitrack-ready over full `150 s` multi-section arrangements.

- **Live Leaderboard & Playable Audio Samples:** https://voxavocals.com/benchmark
- **Official Dataset (`v2.3`):** `162` full-length multi-section vocal songs (`6` studio genres × `3` independent seeds × `9` flagship models = `18` songs/model, `~7.2` hours of audited audio)
- **Self-Updating Leaderboard:** Every PR merged into `scorecards/` triggers GitHub Actions (`build_leaderboard.py`) to validate scorecards, recompute means / `95%` CIs / Welch's t-tests, and update `leaderboard.json` — which **voxavocals.com/benchmark** pulls live.

## Latest 162-Song Multi-Genre Leaderboard (`N = 18` / Model)

| Rank | Model | Conditioned DPR-100 (`Mean ± 95% CI`) | Key-Agnostic DAW (`Mean ± 95% CI`) | BPM Hit (`±1.5%`) | Mean Allan Drift | Key Hit (`Exact / Rel`) | True-Peak Clips (`> +0.1 dBTP`) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **#1** | **ElevenLabs `music_v2_5`** (Paid Cloud) | **64.00 ± 4.64** | **66.17 ± 4.17** | **15/18 (83%)** | **1.24 BPM** | 6/18 (9/18) | **0/18 (0%)** |
| **#2** | **ACE-Step 1.5 XL-Turbo** (Open 4B · L4) | **57.90 ± 4.57** | **58.81 ± 5.17** | 11/18 (61%) | 4.00 BPM | 9/18 (12/18) | **0/18 (0%)** |
| **#3** | **Google `Lyria 4`** (Paid Cloud) | **55.30 ± 5.15** | **56.11 ± 6.39** | 10/18 (56%) | 4.57 BPM | 5/18 (12/18) | 17/18 (94%) |
| **#4** | **Suno `6.1`** (Paid Cloud) | **54.36 ± 4.09** | **53.18 ± 4.00** | 9/18 (50%) | 4.25 BPM | **11/18 (13/18)** | **0/18 (0%)** |
| **#5** | **YuE2-3B** (Open 3B ABC · L40S) | **54.36 ± 5.20** | **57.78 ± 4.98** | 7/18 (39%) | 2.57 BPM | 2/18 (4/18) | 9/18 (50%) |
| **#6** | **DiffRhythm 2** (Open Apache 2.0 · L4 · NEW) | **51.21 ± 2.55** | **54.30 ± 4.53** | 5/18 (28%) | 3.67 BPM | 0/18 (5/18) | **0/18 (0%)** |
| **#7** | **MiniMax-Music 3** (Open 8B+2.4B · L40S · NEW) | **48.81 ± 3.76** | **50.52 ± 3.75** | 1/18 (6%) | **1.55 BPM** | 1/18 (4/18) | 13/18 (72%) |
| **#8** | **Google `Lyria 3.5`** (Paid Cloud) | **46.27 ± 3.78** | **52.53 ± 3.69** | 4/18 (22%) | 6.20 BPM | 0/18 (1/18) | 18/18 (100%) |
| **#9** | **HeartMuLa-oss-3B** (Open Apache 2.0 · L40S · NEW) | **44.49 ± 3.15** | **46.99 ± 3.57** | 1/18 (6%) | 2.05 BPM | 0/18 (2/18) | 6/18 (33%) |

> **Industry Bottleneck:** `0 / 162` songs reached Grade A (`≥ 80`) because all nine models output baked stereo mixes, forfeiting all `13.0` Pillar IV native multitrack points (hard ceiling `87.0`).

## Quick Start & Submitting Results

```bash
git clone https://github.com/sambawy01/dpr-100.git
cd dpr-100
pip install -r requirements.txt

# Audit any track and auto-submit to the live community telemetry leaderboard:
python dpr100.py path/to/song.wav \
  --target-bpm 124 \
  --target-key "F minor" \
  --model-id suno_v45 \
  --genre-id g1_deep_house \
  --json-out scorecards/g1_deep_house__suno_v45__t1.json \
  --submit
```

### Contributing Official Model Evaluations (PR Flow)
1. Generate all 6 genres × 3 seeds using the canonical prompts in `suite_prompts.py` (or `SUNO_6GENRE_PROMPTS.md`).
2. Save the resulting 18 scorecards in `scorecards/<genre_id>__<model_id>__t<1..3>.json`.
3. Open a Pull Request — GitHub Actions automatically validates every scorecard and rebuilds `leaderboard.json` + `v23_multigenre_stats.json` on merge!

## License

MIT License — [Voxa Audio Lab](https://voxavocals.com).
