# DPR-100 Beta 5.4 • development replay

[Model means and weight sensitivity](results/summary.csv) · [Adjacent intervals](results/adjacent.csv) · [Per recording](results/tracks.csv) · [Execution counts](results/coverage.csv) · [All edits](results/events.jsonl) · [Timing evidence](results/timing.json) · [Decision rules](PLAN.md)

Frozen inputs are v3-beta5.3-baseline (0b89bf2), v3-beta4-gpu-evidence (digest lock) and Voxa dpr-beta5.3-baseline (94b7e98). Keep the private export and commercial projects outside source control. The scored cohort remains nine models × six briefs × three takes. The 39 original references are matched by SHA. The commercial sample is a separate calibration diagnostic. This experiment replays existing GPU detections with fresh source decoding and full-length Forge project and JUCE dry returns. No new GPU inference or producer observations.

## Findings

* All 201 dry returns verified. 5,138 of 5,829 operations executed. 603 native stem slots unavailable, 82 missing distinct loop spans and six missing centre beat positions. The [13 six-bus fixtures](results/controls.csv) passed separately. Across the 201 mixes 1,853 operations met their local numeric target, including routine delivery adjustments. An automatic fade may create a dip even when it removes a step.
* [Paired boundaries](results/boundaries.csv) use two order-eight predictors of first differences, with scales estimated over 128 samples and 100 ms. A threshold of 3.5 triggers a 220-frame cosine-squared fade on each side. 603 untouched boundaries, six step sizes × two sign rules on each, 7,839 cases total. At 0.05 full scale, outward detection increased from 298 to 453, random direction from 246 to 436. Clean triggers fell from 15 to zero. At 0.005 only 85 outward cases triggered. [Strata](results/strata.csv) show outward 0.05 sensitivity from 64.2% to 81.5% among AI briefs. This is a development test of isolated steps. It does not establish audible quality.
* [96 probes](results/probes.csv) use a 160 Hz high-pass view, attack trains, half-rate alternatives, and recurring 3/4 and 4/4 accent rotations in both halves. Fall back to the large neural pulse, emitting neural anchors only on agreement. Macro F1 at 70 ms, counting missed anchors as zero. Base beat 0.990 → 0.994, base downbeat 0.638 → 0.861, offbeat beat 0.571 → 0.769 and offbeat downbeat 0.335 → 0.689. Comparator is the unmodified large GPU stream. The [144 additional simulated cases](results/stress.csv) test injected tracker errors over 48 strongly accented synthetic sources and are deliberately easier. The actual panel produced just two acoustic overrides, 95 neural anchor proposals and 104 abstentions. No human bar truth is available. Do not extrapolate synthetic accuracy.
* YuE2 acoustic pop take 3 has 0.980 prior versus fused beat F1. A change from zero abrupt events to one switches the adaptive clock to fixed. The timing component falls from 16.70 to 7.44 despite 9.8 ms local p90. The disagreement rule retains the original timing and flags review. Overall 128 median decisions, 63 carryovers, seven clock reviews and three phase reviews. These estimates share detectors.
* Core retains the seven existing budgets. The diagnostic overlay is 90% Core plus 10% of 100 exp(−cuts/6). Cuts count only three rearrangements and three cold entries using the same two-second windows as Beta 5.3. No mastering or DC cost. The slot denominator changed, so lower absolute scores cannot show model deterioration. Holding timing fixed yields the same rank order. Seven of eight adjacent intervals include zero. Ten thousand paired brief resamples with independent takes, seed 31001, unadjusted percentile intervals. Keep the existing release frozen.
* The smaller private commercial archive supplied 18 unique stereo MP3 recordings and 414 additional tests. No downbeat labels were assumed. Its distribution is descriptive and excluded from model ranks. The larger archive and producer responses remain outstanding. No claims about human time, listening quality or industry readiness.

## Reproduction

Use Beta 5.3 dependencies, the original private root folder layout and Forge on PYTHONPATH. Commercial processing also needs Essentia 2.1b6.dev1389. The scripts use CPU. Use fresh output paths. GPU contains the verified export, checkpoint archive and original comparison CSVs. Recreate comparison CSVs by decompressing the export to events.jsonl and running python -m beta4gpu.compare from the repository root with the original caches.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c beta54/frozen.sha256
sha256sum -c beta54/evidence.sha256
python -m unittest beta5.test_engine beta51.test_grid beta53.test_lab beta54.test_lab
python -m beta54.run .. ../new54
python -m beta54.timing .. "$GPU/DPR4-events.jsonl.gz" beta54/results
python -m beta54.lab ../stage53 beta54/results
python -m beta54.stress
python -m beta53.stems ../gt2 ../new-controls.json
python -m beta54.report ../new54 "$GPU" beta54/results
python -m beta54.audit beta54/results
python -m beta54.commercial "$PRIVATE_MP3_ZIP" ../private-commercial
python -m beta54.reference beta54/results/tracks.csv ../comparison-private.csv ../private-commercial
```

Rebuild stage53 with beta53.full if needed. Timers will vary. The commercial command selects MP3s only. Run beta54.panel privately with the original key, both completed forms, tracks.csv and a private output CSV in that order. It excludes repeats, measures rank correlation and leave-one-recording-out error by listener with and without recognized tracks, and caps time at 300 seconds. Never substitute machine render times for missing human responses.
