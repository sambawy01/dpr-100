# DPR-100 Alpha 3 • repair cost and control adherence

[Study results](results/README.md) · [Core](results/alpha3.csv) · [DPR-C](results/dpr_c.csv) · [Paired track records](results/tracks.csv)

Two endpoints answer different questions. Core estimates the usefulness of the delivered stereo mix in a constant-tempo 4/4 session after allowing specific corrective actions. DPR-C measures how closely the delivery matches one published song brief. Do not average the two leaderboards or transfer grade thresholds from v2.3.

## Core

We preserve the [seven caps and technical measurements](../alpha2/README.md). Starting at each Alpha 2 result, choose the higher utility of leaving the delivery untouched or correcting a specific issue. A candidate's utility is its remeasured or modeled score minus operation count times the unit price minus any explicit side-power cost. This option cannot reduce the raw score. A higher score reflects the new treatment of correctable issues, not a better generation.

**Calibration unit.** [Eighteen reference jobs](results/calibration.csv) inject piecewise-linear 60, 100 or 140 ms drifts with a turning point every 16 beats into 150-second beat timelines at the six test tempos. Fit on alternating observations at 30 ms tolerance and check held-out beats. The median number of control points, including endpoints, at 100 ms is 19. We assign that workload half the 20-point timing budget. Hence 10/19 points per action. The workload is measured, but the ten-point budget, equivalence of unlike operations, slope limit and collateral charge are assumptions. This is an operation-count calibration only. It cannot predict human minutes or acceptance. All 18 fixtures have known clean breakpoints on training beats, so the zero residuals are implementation checks, not generalization evidence.

| Trial | Verification | Charge |
|---|---|---|
| Rendered waveform | Copy the original native floating-point stereo decode. Subtract channel means if maximum absolute offset exceeds .001. Apply a 5 ms sine-squared fade at each endpoint above .01. Recheck 4× interpolated peak when samples change. For positive peaks apply linked gain to −0.2 dBTP and propagate the gain linearly. Recheck DC and endpoints. | One each for DC, gain and each edge. Accept the bundle only for a net gain in combined signal and structure. |
| Warp map | On a reliable clock only, retain the fitted 4-beat groove and fit piecewise linear residual corrections to alternating beats at 65, 45, 30 and 20 ms tolerance. Reject index collisions, corrections above 10% local slope or more than 60 points. Compare median and P90 on intervening beats. | Each chosen anchor including both endpoints counts once. Retain original jitter, structure and editability costs. This is a timing-map simulation. No time-stretched master is claimed. |
| Mono translation | Simulate 3, 6 or 12 dB side attenuation in the stored 25–120 or 25–250 Hz bands with mid unchanged. Recompute translation for each of six configurations. | Three actions plus 12 times the fractional power removed. This is a band-power simulation. No rendered remix is claimed. |

Preserve uncorrected local pitch, source continuity and editing measurements. No speculative vocal reconstruction, replacement or compositional editing. Cross-effects of combining separately tested corrections are unknown. No measurement proves that a rendered correction sounds acceptable. Calibration needs logged independent human repair sessions. [Sensitivity](results/sensitivity.csv) covers half and double prices plus the waveform-only counterfactual.

## DPR-C • ten control dimensions

The same detector outputs are compared against all six frozen prompts, one matching and five counterfactuals per track. All 100 points are computed from the delivered version before repairs. [Exact scoring code](controls.py) and [target definitions](../suite_prompts.py) are authoritative. Squared inverse decay gives half credit at tolerance plus half-width.

| Component | Cap | Measurement |
|---|---:|---|
| Tempo | 15 | Absolute relative error from independent Core grid. 0.5% tolerance and 3.5% half-width. Also report strict ±1.5% hits. |
| Key | 15 | Accompaniment peak-interpolated chroma plus bass profiles, 24 key correlations. Exact 15, relative 8, same-mode neighboring fifth 4, parallel 3, otherwise zero. Flag close matches using stored margin. |
| Meter | 5 | Fraction of downbeat intervals near four inferred beats. This is specific to this 4/4 suite. |
| Chords | 10 | Downbeat-synchronous accompaniment chroma, bass and triad estimates. One cyclic alignment of the four-bar loop for the whole song. Same root with wrong quality gets half. Where requested, sevenths and ninths contribute 20% within the chord match. |
| Style | 10 | Five points each for genre and instrument-group rank support from Jamendo tags. Equivalent labels are pooled. Full rank credit for the top tag, half with five genre or six instrument tags ahead. Coarse vocabulary cannot verify oud, a particular synth or exact production technique. |
| Arrangement | 15 | Ordered three-word lyric cues across sections (6), late percussion reduction and recovery (5), intro and outro duration relative to four bars using vocal activity (2 each). These are proxies. Half-time may resemble a reduction. |
| Duration | 10 | Absolute error from 150 seconds, 3-second tolerance, 15-second half-width. No trimming. |
| Lyrics | 10 | Ordered word F1 from longest common subsequence with all target words including repeated choruses. English tiny.en, no target prompt, greedy 30-second chunks. Recognition errors and hallucinations affect scores. This also affects the cue part of arrangement. |
| Vocal specification | 5 | Sustained vocal activity (2) and the requested synthetic vocal character tag (3). The binary tagger reflects training categories, not a claim about performer identity. Breathiness, distance and processing are not individually verified. |
| Production | 5 | A440 tuning (1), remaining four shared among brief-specific LUFS, peak risk and mono compatibility when requested. Mono risk uses the original broad-band translation diagnostic. |

The comparison of all six prompts is a diagnostic for distinguishing these six briefs. It cannot identify prompt sensitivity causally because the briefs differ simultaneously in lyrics, BPM, genre and key. Duration and meter are common targets. The [control stress tests](results/sensitivity.csv) separately drop lyrics plus arrangement, classification-dependent tags plus arrangement, and tonal inference. The four-control subset uses tempo, meter, duration and explicit production checks only.

## Evidence and limits

The release identifies the intended prompts. Individual model request payloads, structured parameter settings, failed generations and producer logs are unavailable. This is an as-delivered common-brief panel. All 162 observations remain in the primary analysis. The optional --modes JSON maps track IDs to text or maximum and creates separate tables only with complete six-brief, three-take panels for each submitted model per mode. Never infer mode from the brand. The measurements are automated estimates. No human validation or cross-engine equivalence is implied.

Bootstrap intervals use 10,000 paired resamples of briefs with independent within-brief take draws per model and seed 31001. Ranks use two-decimal ties. Percentile intervals are unadjusted exploratory ranges. The sample has only six different musical briefs. Codec, original model version and provider processing can be confounded. The formulas were frozen after reviewing prior pilot results. Use new briefs for confirmation.

## Reproduce

Use the [Alpha 2 environment and inputs](../alpha2/README.md) including the native mixes, original masks, and tracked measurements. Run in the repository root. Use fresh output directories when changing any model or measurement. Download model files under their respective terms, without redistributing weights. Before commercial deployment check the [Essentia model terms](https://essentia.upf.edu/models.html) or obtain commercial rights. This pilot uses the models locally for research.

```sh
python -m pip install -r alpha/requirements.txt ctranslate2==4.6.2 tokenizers==0.21.4
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p ../models/asr ../models/tags
asr=https://huggingface.co/Systran/faster-whisper-tiny.en/resolve/0d3d19a32d3338f10357c0889762bd8d64bbdeba
for f in model.bin vocabulary.txt tokenizer.json config.json
do
  curl -fsSL "$asr/$f" -o "../models/asr/$f"
done
for base in feature-extractors/discogs-effnet/discogs-effnet-bsdynamic-1 classification-heads/mtg_jamendo_instrument/mtg_jamendo_instrument-discogs-effnet-1 classification-heads/mtg_jamendo_genre/mtg_jamendo_genre-discogs-effnet-1 classification-heads/gender/gender-discogs-effnet-1
do
  for ext in json onnx
  do
    curl -fsSL "https://essentia.upf.edu/models/$base.$ext" -o "../models/tags/${base##*/}.$ext"
  done
done
python -m unittest discover -s tests -v
python -m alpha3.recognize ../release/mixes ../masks2 ../models/asr ../words3 4
python -m alpha3.tag ../release/mixes ../models/tags ../tags3 2
python -m alpha3.musical ../masks2 ../chords3 2
python -m alpha3.repairs ../release/mixes ../masks2 ../repair3 2
python -m alpha3.report .. ../report3
```

The music classifiers use 16 kHz, 512-sample Hann windows, 256-sample hops, Slaney mel bands and 128-frame patches including the final patch. Lyric recognition uses a separate 11.025 kHz reconstruction from cached two-source masks, resampled to 16 kHz. The public report contains aggregate recognition diagnostics without transcript text or recordings. ASR weights and tagger weights have pinned checksums. For technical attribution see [Whisper](https://github.com/openai/whisper), [CTranslate2](https://github.com/OpenNMT/CTranslate2), [Discogs-EffNet and classification heads](https://essentia.upf.edu/models.html), and the upstream credits in Alpha 2.
