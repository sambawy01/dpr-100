# DPR-100 v3 Alpha 7

[Results](results/README.md) · [Model means](results/comparison.csv) · [Individual deliveries](results/tracks.csv) · [Evidence](results/evidence.json)

## Protocol

The annotated local tag `v3-alpha6-baseline` fixes 721bd6da71a5b08afb384ed4393873dbdbb50d0a. Checksums for Alpha 6 and the earlier protocols guard against accidental baseline drift. The detectors and first lab design were committed at 374be4d before computing the ranked table. The archived trial at 2bcae3e resolved the three original abstentions but failed two additional deep-tremolo comparisons. That prompted a smooth-fade guard at 7d95551. All revised detectors were replayed before reporting. Development used the six historical musical briefs, previous failures and synthetic probes. This is regression testing. There is no external producer calibration or fresh model panel.

All 162 original files are verified and decoded in full with FFmpeg at 12 kHz stereo. Recompute direct-mix pitch, narrow-band evidence and stereo interruptions. Reproduce the predecessor's continuity scores using the new decode and independently sum the locked ten control contributions. Reuse the five unchanged as-delivered technical measurements for timing, structure, signal, translation and editing. Preserve the [Alpha 6 weighted geometric mean](../alpha6/README.md) and all allocations. No repair allowances or source separation. Neither the model nor the prompt is supplied to the detectors.

### Pitch support under amplitude modulation

[Implementation](pitch.py). Keep the Alpha 5 64 ms Hann analysis, 10 ms hop, 2048-point FFT, 13-frame trajectory fit, threshold of 30 supported trajectories and glide/vibrato residual scoring. Alpha 6 rejected a trajectory if its peak amplitude fell outside one half to twice the center amplitude. A changing common gain could disqualify every trajectory. Evaluate that ratio on peak magnitude divided by the strongest analyzed bin of the same frame. Require the center and all observations above 5% and 2.5% of the 95th percentile reference level respectively. A change of dominant instrument can change relative prominence. The rule still abstains on insufficient evidence. It cannot identify musical intent.

### Continuity

[Implementation](continuity.py). Keep the earlier 1 ms stereo power and first-difference test, 4–90 ms contrast windows and persistent narrow-band search. Add the following checks.

1. Find sample-resolved digital interruptions of 4–100 ms below 1e−8 amplitude with active flanks and an abrupt return. Run this check on the stereo pair and each side.
2. Check each side separately for at least 10 dB contrast with continuing energy on the other side. Deduplicate overlapping candidates, prioritizing digital interruptions, then greater depth, then bilateral evidence on a tie.
3. Identify regular and interleaved periodic patterns as in Alpha 6. Compare 48 ms of audio on both sides of each candidate, separated from the gap by 4 ms. Treat a normalized dot product above 0.93 within eight seconds, on the same channels with widths within 2 ms, as repeated context. Exempt periodic dips below 16 dB or those with this evidence of a repeating phrase. For at least eight periodic candidates, look for smooth troughs. Compare the nearest 4 ms of each flank with the energy 12–24 ms away. Less than one fifth of that energy on both sides indicates an ongoing fade. In a regular run of eight candidates, six such fades protect the remaining nondigital troughs if interval range is within the greater of 12 ms or 5% of the median. Exact digital interruptions do not qualify for this fade guard. Deeper periodic interruptions over changing audio otherwise remain chargeable.
4. Each included event contributes a linear fraction of the excess contrast, saturated at 32 dB. Scale by square root of width up to 10 ms and by 0.5 on one side. Alpha 6 squared the contrast fraction. Narrow candidates over 90 ms from a broadband event retain a half unit each.

    units = clamp((depth_dB − 8)/24, 0, 1) × min(1, sqrt(width_ms/10)) × channel_weight
    continuity = 10 / (1 + 10 × total_units / seconds)

These thresholds are provisional. A deliberate hard gate over changing audio may be penalized. Damage copied into a repeating phrase may be exempted. Cases with the same samples and different intent are intrinsically ambiguous. Expose the decisions and retain full event times in milliseconds. Original-track events are risk indicators without human labels.

## Validation design

- [Neutrality](results/neutrality.csv) replays the 80 Alpha 6 fixtures, including references, plus eight new combined vibrato/tremolo variants and references. Known beat times isolate the scoring system. Unchanged pillars are reused for identical previously scored fixtures. For former abstentions and new audio the same five equations run directly, bypassing an obsolete pitch gate in the legacy lab. Compare against each group's reference at ±2 Core points.
- [Motion](results/pitch.csv) varies glide, vibrato and random pitch jitter, with and without strong gain modulation. [Real-background stress](results/tremolo.csv) applies a hash-seeded sinusoidal gain at 4–8 Hz with depth 0.34–0.46 to each recording's 45–57 s window. Compare the two affected pillar scores directly. This is a different experiment from the full Core screen.
- [Localization](results/localization.csv) counts both a candidate within ±12 ms and whether positive penalty mass was assigned in that window. All 3,240 prior challenge rows are checked against their locked outcomes. Two additional panels test four 20 ms cuts 1.5 seconds apart and randomized cuts alternating between stereo sides. [Trials](results/challenge.csv) contain the unmodified matched windows. Their counts are paired coincidences, not a recording-wide false positive estimate.
- [MP3 stress](results/codec.csv) encodes original and edited copies of seconds 20–28 together with a second of silence between. Starting from the 12 kHz decode, upsample to 44.1 kHz, encode via libmp3lame at 192 kb/s and return to 12 kHz with duration checked. This is an extra codec pass, including for sources already compressed.
- [Envelope controls](results/envelopes.csv) compare a full-depth smooth gain cycle and 15 ms silences on two signal types at four periods, adding jitter to the silences in one variant. Both timing and envelope shape are varied. Follow-up probes are descriptive. They share no human reference labels.
- [Contrasts](results/contrasts.csv) use 10,000 paired bootstrap draws as before, resampling briefs and takes with seed 31001. Unadjusted 95% percentiles on six briefs. The comparison includes changing only pitch or gaps, charging or excluding trains, joint-channel-only broadband evidence, omissions of each changed pillar and additive scoring. Omission weights are renormalized. Ranks tie at two decimals.

## Reproduction

Use the [Alpha 6 environment](../alpha6/README.md) plus FFmpeg with libmp3lame. Only original release/mixes and checked-in historical measurements are needed. Use a fresh parent directory per run. Keep decoded audio outside the checkout.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c alpha7/baseline.sha256
python -m alpha7.decode ..
python -m alpha7.report .. ../report7
python -m alpha7.challenge .. ../report7
python -m alpha7.codec .. ../report7
python -m alpha7.modulation .. ../report7
python -m alpha7.envelopes ../report7
python -m alpha7.lab ../report7
python -m unittest discover -s tests -v
```

Tests check the committed results and regenerate small fixtures. Compare the fresh report to those results separately.
