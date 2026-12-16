# DPR-100 v3 Alpha 5

[Study results](results/README.md) · [Comparison](results/comparison.csv) · [All tracks](results/tracks.csv) · [Events and trajectories](results/evidence.json)

Alpha 4 is tagged `v3-alpha4-baseline` at 0759d09254028ef1f4561377f71cd67e1ff7f64b. Alpha 3 remains tagged at 568ae8f. The two new estimators and initial lab were frozen at 5772027 before the final panel ranking. Development included Alpha 4 fixtures and preliminary inspection of unlabelled detector outputs. The material is a regression panel. A blind producer study and independent test songs are still required.

## Scope and calculation

Decode each original, verified file to stereo float32, 12 kHz via FFmpeg. Evaluate the complete duration. No stems or source models. Five unchanged Core pillars, including the Alpha 3 repair adjustments, are taken from the [locked Alpha 4 table](../alpha4/results/tracks.csv). Verify that they and the two former components reconstruct Core 4. Replace harmony (15) and performance (10) only. The total is the sum of all seven. Resum all ten original DPR-C components on the same 94-point budget. No change to control detectors or interpretation.

The two detector formulas and budgets are engineering hypotheses. They have no calibration to human minutes or acceptance. See [source](detect.py) for exact thresholds.

### Harmony

Use mean channel magnitudes, a 64 ms Hann window every 10 ms and a 2048-point FFT. Follow sustained spectral peaks starting near 305–2396 Hz every 30 ms. Enforce local prominence, a two-bin maximum step and level consistency across 13 observations. Interpolate log-magnitude peaks and convert frequency trajectories to cents. Require at least 30 retained trajectories. Overlapping observations are correlated.

For each trajectory regress on a constant, a linear glide and sine/cosine pairs at one candidate rate (3, 5, 7 or 9 Hz). Keep the lowest RMS residual. This allows smooth motion without classifying musical intent. The fit is local and can absorb short defects. Fast changes can also leave the tracking window. Observations on adjacent tones may interact.

For median residual m, 90th percentile q in cents and percentage p above 12 cents, award

    H = 5/(1+(m/5)^2) + 7/(1+(q/14)^2) + 3/(1+(p/10)^2)

### Continuity

Run two independent searches. First find 5–90 ms near-silence below 0.003 of 95th-percentile RMS on a 1 ms grid. Both 10 ms flanks must exceed 0.1 of the reference. Next use 16 ms Hann spectra with 2 ms hop to find deep local valleys between persistent same-bin maxima. Check 20 ms on both sides to reject accidental matches. Enforce spacing between narrow candidates and deduplicate against broadband events within 60 ms. Stored times are approximate milliseconds from track start.

With B broadband events and N narrow candidates over D seconds, award

    R = 60*(B + 0.5*N)/D
    P = 10/(1+(R/6)^2)

A narrow candidate gets half the weight because its origin is less certain. The six-event half-credit rate is provisional. This conservative measure can saturate at ten. It can miss low-level interruptions, close-frequency interference and long gaps. Hard rhythmic gating can resemble corruption. The detector cannot infer intent from identical samples.

### Validation and statistics

- [Matched tests](results/neutrality.csv) run the Alpha 4 seven-pillar laboratory and substitute the two new measurements on the same generated stereo audio. Score all 27 original comparisons and the six former vibrato failures. Four additional comparisons vary carrier, rate and depth. The two-point screen is descriptive. Known beat times bypass tracking. Baseline rows count as controls only.
- [Modulation](results/modulation.csv) varies smooth and random trajectories. [Holes](results/holes.csv) uses seven known gaps in eight seconds, three frequency combinations and five bed levels. A hit is within 12 ms of onset. Patterns are repeated, so counts are descriptive.
- [Excerpt cuts](results/challenge.csv) insert four digital cuts of 5–50 ms after decode at 1, 3, 5 and 7 s in the 30–38 s excerpt of each delivery. The paired unmodified windows check accidental coincidences. The cuts are at fixed positions and widths are confounded with position. Compressed re-exports and analog losses are outside the test.
- [Overlay](results/overlay.csv) compares a steady lead with a vibrato lead on the same 45–53 s real excerpt. Carrier, depth and rate use a per-file hash seed. Only H + P are evaluated. This follow-up stresses interactions with recorded backgrounds. It is not a test of annotated human singing.
- [Paired contrasts](results/contrasts.csv) use 10,000 resamples of the six briefs, then takes within model and brief. Seed 31001 pairs identical track draws across versions. Report exploratory 95% percentile intervals without multiplicity adjustment. Omission scenarios rescale the remaining cap to 100. Ranks tie at two decimals. The old data informed development.

## Reproduction

Use the [Alpha 4 environment and audio inventory](../alpha4/README.md) from the repository root. Only original mixes and the committed measurements are needed. Use a fresh parent directory containing release/mixes for each new run. The commands below use the parent of this checkout.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c alpha5/baseline.sha256
python -m alpha5.run ..
python -m alpha5.report .. ../report5
python -m alpha5.lab ../report5
python -m alpha5.challenge .. ../report5
python -m alpha5.overlay .. ../report5
python -m unittest discover -s tests -v
```

Compare new outputs with the archived results before changing code or versions. The tests use the committed panel.
