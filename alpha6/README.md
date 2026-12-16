# DPR-100 v3 Alpha 6

[Results](results/README.md) · [Track measurements](results/tracks.csv) · [Model comparison](results/comparison.csv) · [Paired contrasts](results/contrasts.csv)

This development profile asks how a delivered stereo mix behaves when imported into a fixed-clock 4/4 session. The Alpha 5 snapshot is tagged `v3-alpha5-baseline` at ec287b7. [Hashes](baseline.sha256) and earlier manifests protect the inputs. Commit ac4fc2d fixes the detector, pooling rule and initial lab before the final model comparison. Development saw previous results and preliminary unlabelled detector outputs. After encountering insufficient observations in the tremolo test we added explicit abstentions and a milder test. No ranking weights or thresholds changed in response.

## Core

For each delivery, let b be the seven existing pillar caps (20 timing, 15 harmony, 15 structure, 15 signal, 12 mix, 10 performance continuity, 13 editing). Let x be each raw pillar contribution. The score is

    loss_i = 1 − x_i / b_i
    Core6 = 100 × (1 − sqrt(sum_i (b_i / 100) × loss_i²))

Compute track scores before averaging. This is a weighted root mean square of fractional losses. It preserves the endpoints, monotonicity and scores for equal fractional losses. More concentrated weaknesses carry more risk at the same additive total. For instance, total failure on the 12-point mix pillar costs 34.64 points with all other pillars perfect. The old caps therefore represent weights, not maximum deductions. This is an explicit design judgment. A sparse but inaccurate detector can be amplified. No percentile mapping, fitted brand coefficients, target score distribution or empirically justified pass mark.

The primary score uses original measurements before repair allowances. Preserve the previous repair policy as a secondary scenario. The [comparison](results/comparison.csv) includes the following successive changes and counterfactuals.

| Field | Interpretation |
|---|---|
| core5 | Frozen sum after the selected repairs |
| delivered5 | Same sum before repairs |
| additive6 | Change continuity only on the delivered sum |
| core6 | Pool delivered losses by weighted RMS |
| rms_prepared | Same RMS with the old selected repairs and their costs |
| rms_old_continuity | Same RMS with old continuity |
| intermediate and strict | Loss power means with exponents 1.5 and 3 |
| half_rate and double_rate | Vary the measured continuity burden by ½ and 2 |
| charge_trains | Include all repeated broadband candidates |
| c6 | Recomputed unchanged DPR-C from the ten stored controls using the same 94-point budget |

All original recordings are verified and decoded in full. Regenerate Alpha 5 trajectories and spectral candidates. Use hash-matched Alpha 4 stereo clocks and frozen technical features from the original waveforms for unchanged metrics. Check each previous pillar against its Alpha 5 value within 0.000001 before scoring. No separation inference runs. The Alpha 3 repair trials provide a historical counterfactual only.

## Continuity

[Implementation](core.py). Keep Alpha 5 narrow-band evidence. Replace the binary broadband condition with local comparisons on 1 ms stereo mean-square frames and first differences. Search 15 widths between 4 and 90 ms. Check the first and final 4 ms and whole interior against the weaker adjacent 8 ms shoulder. Use the smaller contrast in the two spectral views. Ignore flanks below 0.0004 times the 95th percentile power. Candidates start at 8 dB and require 100 ms spacing. Keep approximate onset, width and depth in [evidence](results/evidence.json).

    event = clamp((depth_dB − 8)/24, 0, 1)² × min(1, sqrt(width_ms/10))
    R = (sum of nonperiodic events + 0.5 × remaining narrow events) / minutes
    performance = 10 / (1 + R/6)

Narrow events within 90 ms of a broadband candidate are deduplicated. Mark sequences of four or more evenly spaced broadband events as ambiguous when successive intervals have range at most the larger of 5 ms and 2% of the median. Preserve flags for review and omit their broadband penalty in the primary score. This can protect deliberate gating and can miss repeated technical damage. Irregular creative gating may still trigger penalties. The 6-unit half-credit anchor stays fixed. Using a linear rate inside the denominator gives isolated events more influence. Soft evidence can come from musical articulation. Detector values are hypotheses about risk, without verified repair minutes or producer acceptance.

## Validation design

- [Neutrality](results/neutrality.csv) uses known beat times, the same Alpha 5 carriers and the two-point screen. Compare sidechain envelopes, gating and tremolo to dry at three roots. Missing evidence means unscorable. Full panel scoring errors are fatal. These deterministic comparisons cannot establish population equivalence.
- [Dose response](results/attenuation.csv) uses six 20 ms dips with either irregular or regular intervals on one synthetic stereo bed.
- [Challenges](results/challenge.csv) use paired unedited windows. Repeat the Alpha 5 fixed positions 30–38 seconds into the decoded songs. Rotate widths randomly at jittered times between 60 and 68 seconds with per-file seeds. Repeat the latter with 12, 18 and 24 dB attenuation and digital cuts. Count localization within ±12 ms. Alpha 5 and Alpha 6 see identical samples. "charged" tests whether any localized evidence contributes to the penalty. The original windows repeat across attenuation levels. Repeated observations are dependent. No claim of session-wide specificity or transfer to codec damage.
- Use the prior paired bootstrap of six briefs and three takes, seed 31001, 10,000 draws, unadjusted 95% percentiles. Tie ranks at two decimals. See [omit-one-pillar](results/omit.csv) and [ceiling counts](results/distribution.csv). The latter reports exact maxima, two-decimal maxima and near maxima separately.

## Reproduction

Use the [Alpha 5 environment](../alpha5/README.md), FFmpeg with Rubber Band, original release/mixes and [Alpha 3 repair3 cache](../alpha3/README.md) under the parent directory. Generated stereo arrays stay outside Git. Use fresh directories for new runs.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c alpha6/baseline.sha256
python -m alpha6.decode ..
python -m alpha6.report .. ../report6
python -m alpha6.challenge .. ../report6
python -m alpha6.audit ../report6
python -m alpha6.lab ../report6
python -m unittest discover -s tests -v
```
