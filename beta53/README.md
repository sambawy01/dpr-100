# DPR-100 Beta 5.3 • Forge production lab

[Model comparison](results/summary.csv) · [Scenarios](results/coverage.csv) · [Per recording](results/tracks.csv) · [Event log](results/events.jsonl) · [Weight sensitivity](results/sensitivity.csv) · [Conditional intervals](results/adjacent.csv) · [Stem controls](results/controls.csv) · [Edit controls](results/boundaries.csv)

This offline development experiment measures the cost of a fixed editing policy. An operation count is observable. How much an engineer would have to do, how long it would take and whether the edit sounds better remain open questions. Keep the published scores frozen. Beta 5.1 supplies the last scored Core, including its existing timing carryovers and proposed grids. Beta 5.2 is a GPU collector. No incomplete GPU run or listener data enter this comparison.

## Twenty-nine scenarios in execution order

Each test starts from the unmodified dry source or a slice of that source. No previous correction propagates. The full pass verifies the input hashes and decodes to 44.1 kHz stereo float32. A, B and C are two-second windows beginning at 25%, 50% and 75% of the possible start range. These windows are reproducible stress tests. They need not coincide with musical sections.

| IDs | Operation | Observation |
|---|---|---|
| 1–3 | FFmpeg import, Voxa Forge DAWproject write/reopen, DawDreamer JUCE dry render | Baseline PCM SHA-256 at each step, project metadata, transport, routing and length |
| 4 | Project a constant clock from the first detected beat | 90th percentile absolute timing error in ms against the saved grid. No claim of true tempo |
| 5–7 | Double the first, middle and last available eight-bar selections | JUCE render, seam ratio and paired fades where triggered. Deduplicated selections retain the scheduler order. A two-selection recording occupies slots one and two |
| 8 | Fold down to mono | Mid power divided by stereo mean power |
| 9 | Set delivery headroom | Apply one common gain only above −1 dBFS sample peak. This is a delivery choice and does not diagnose clipping |
| 10 | Remove DC offset | Subtract both channel means if either exceeds 0.001 full-scale magnitude |
| 11–12 | Export and reread 24-bit and 16-bit PCM WAV | Frame and rate checks, RMS difference, return hashes |
| 13–16 | Change tempo to 90% and 110%, transpose −2 and +2 semitones | Stereo-linked FFmpeg Rubber Band on B, quality pitch and smooth transients, JUCE return, duration error, RMS and peak |
| 17–18 | JUCE bus compressor at 2:1 and 6:1 | B at −18 dB threshold, 10 ms attack and 120 ms release, output level and difference RMS |
| 19–21 | Skip A→C, reverse section order C→B, repeat B→B | Rendered join, measured boundary step, conditional paired fades |
| 22–24 | Trim into A, B and C from silence | Cold entry, conditional fade and rerender |
| 25 | Snap a central detected beat in B to the nearest project pulse | Slip the clip with zero padding above 35 ms. Verify the target sample. This tests one placement, no elastic correction of an entire performance |
| 26 | Sample-rate round trip | Polyphase 44.1→48→44.1 kHz on B, JUCE render and difference RMS |
| 27–29 | Stem bus integrity, sum null, isolated bass gain | Separate six-source fixtures with aligned audio. Verify each bus, residual versus mix and −3 dB for eight bars with untouched tail |

No native sets accompany the stereo panel. The three stem scenarios use beta53.stems.evaluate on 13 controlled projects. No inferred stems or model credit. Missing beat support also produces an explicit abstention. No scoring of transforms by raw waveform similarity. Windowed transforms do not establish whole-song robustness.

## Cost and sensitivity

A join is flagged when the maximum channel step exceeds the pooled 99th percentile of absolute within-side sample differences in the surrounding 100 ms on each side, floored at 0.001. The edit ramps each side to zero over 220 frames. A successful zero boundary can still have an audible dip. Silent entries have a silent left side. The clean controls rejoin contiguous audio at window centres. Paired positives add a 0.05 full-scale step in the direction of the existing jump. This checks one severity and cannot validate perceptual quality.

One paired fade, gain adjustment, DC removal or clip move counts as one operation. Timers cover the triggered edit and return checks under concurrent load. They exclude detection and have no mapping to human time or fees. Each event records the local before and after measure, action, elapsed milliseconds and return hash when triggered. Snap reports placement error. Fades report normalized discontinuity. Peak and offset use linear full scale.

The exploratory score uses only the eight always available interventions in tasks 9, 10 and 19–24. For count C, repair utility is 100 exp(−C/8). Candidate = 0.90 × Beta 5.1 + 0.10 × utility. Eight is the number of opportunities. Neither the scale nor the weight has been fitted to producers. The score level moves mechanically under this formula. Keep actual costs alongside the score. Higher counts may reflect mastering, loudness, cut location or intentional transients. Six of eight opportunities involve fades. Check the 5% and 20% blends and alternatives that balance four task families, exclude headroom or use only cuts. Use the paired-brief, independent-take bootstrap with 10,000 draws, seed 31001, on the six matched briefs with three takes each. Adjacent intervals are descriptive, conditional on the sample and unadjusted for selecting neighbours. Reference tracks are context only.

## Replay from the DPR repository root

Use the Beta 5.1 folder layout with the source mixes and references under ROOT, and the original 13 ground-truth projects under ROOT/gt2. Use a fresh private RUN outside the repository. The two-second stage includes audio. Never commit it. The Forge checkout supplies music.py from Voxa e48db8b. This uses the existing offline engine and independent numeric measurements. It does not drive a commercial workstation UI.

Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, SoundFile 0.14.0, DawDreamer 0.9.0, FFmpeg 7.1.5 with Rubber Band. Set ROOT, RUN and FORGE to absolute paths first.

```sh
export PYTHONPATH="$FORGE:." OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c beta53/baseline.sha256
python -m unittest beta5.test_engine beta51.test_grid beta53.test_lab
mkdir -p "$RUN/results"
python -m beta53.full "$ROOT" "$RUN/stage"
python -m beta53.tasks "$RUN/stage" "$RUN/tasks"
python -m beta53.stems "$ROOT/gt2" "$RUN/controls.json"
python -m beta53.boundaries "$RUN/stage" "$RUN/results/boundaries.csv"
python -m beta53.report "$RUN/tasks" "$RUN/controls.json" "$RUN/results"
python -m beta53.audit "$RUN/results"
```

## Recorded run and decision

All 201 source and PCM checks passed. Of 5,829 panel slots, 5,138 ran, 603 lacked supplied stems, 82 lacked distinct eight-bar spans and six lacked an eligible centre-window beat. The 39 extra stem control operations passed separately. The initial 440 Hz test exposed a 2.20 Hz error on acceleration with the default settings. After switching to quality pitch and smooth transients, all four tone checks passed within 2 Hz and all 201 edit passes were rerun. The test checks one sustained tone. It cannot establish transient fidelity.

The policy performed 1,638 actions across independent tests. Summed trigger timers were about 219 seconds, including overlapping workers. All local target checks passed. On 603 paired boundaries, the detector triggered on 15 unchanged joins and 298 injected steps. This limited detection rate and the difference between automatic fades and real producer work argue against promoting the blended score.

Suno rises from eighth to fifth at 10% but falls to seventh without headroom and eighth using only cuts. Lyria 3.5 moves from fifth to seventh at 10% and stays fifth at 5%. Seven of eight adjacent 95% intervals cross zero. Only MiniMax versus DiffRhythm excludes zero. The reference mean cost is 5.85 actions out of eight, versus 5.48 on generated mixes. This is compatible with strong delivery and repertoire effects. Do not treat this as evidence that AI tracks need less professional work.
