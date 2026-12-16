# DPR-100 Beta 5.0 · Offline DAW testing

[Panel summary](results/summary.csv) · [Per-file diagnostics](results/tracks.csv) · [Render hashes and loop boundaries](results/events.json) · [Calibration](results/calibration.json)

## Run results

All 201 decoded mixes and 416 two-cycle bounces returned sample-exactly in both paths. The original material totaled 592.58 minutes. Of 416 loops, 410 ended on a listed anchor in the same detector stream. Sixty files had no proposed downbeat and two more lacked a qualifying span. Eight of the 139 tested recordings had inherited timing values in Beta 4. Coverage is conditional on the detector. It measures neither artistic merit nor the fraction a producer could edit by hand.

| Group | Files | Loopable by grid | Loops | Paired | Short ms | Long ms | Within 70 ms, short → long |
|---|---:|---:|---:|---:|---:|---:|---:|
| AI | 162 | 120 | 359 | 119 | 62.29 | 10.68 | 70 → 96 |
| references | 39 | 19 | 57 | 19 | 40.0 | 7.41 | 14 → 19 |
| ace_xl | 18 | 6 | 18 | 6 | 113.7 | 52.05 | 3 → 4 |
| diffrhythm_2 | 18 | 8 | 24 | 8 | 69.81 | 6.13 | 5 → 7 |
| elevenlabs_v25 | 18 | 15 | 45 | 15 | 69.12 | 5.83 | 8 → 15 |
| heartmula_3b | 18 | 15 | 45 | 15 | 39.52 | 24.04 | 11 → 14 |
| lyria_35 | 18 | 12 | 36 | 12 | 51.62 | 7.21 | 10 → 12 |
| lyria_4 | 18 | 18 | 54 | 18 | 56.83 | 4.81 | 11 → 18 |
| minimax_music3 | 18 | 13 | 39 | 13 | 98.34 | 48.59 | 4 → 7 |
| suno_61 | 18 | 18 | 54 | 18 | 65.27 | 70.85 | 11 → 9 |
| yue2_3b | 18 | 15 | 44 | 14 | 67.81 | 18.37 | 7 → 10 |

Short and long columns give median absolute first-loop length mismatch. The longer estimate reduced mismatch on 108 of 138 paired tracks. The within-70 ms count increased from 84 to 115. Suno went from 11 to 9, so retain both methods until independent timing annotations are available. All 78 synthetic buses returned intact on the separate calibration run. All 13 dry sums nulled exactly and all controlled gain edits restored the untouched region.

Observed elapsed times from worker startup were 171 s for the direct pass and 211 s through the host on a shared CPU environment. Jobs overlapped and shared caches. These are operational timings, not a controlled speed comparison.

## Scope

The companion Voxa change is commit c632783 on feat/dpr-beta5. Its existing music.build_dawproject_bytes writer accepts an optional audit manifest, supports the detected meter in this mode and escapes track names. Existing web exports omit private diagnostics. The offline runner invokes this writer in-process. No web deployment, API credentials, billing calls, model requests or source separation are involved.

This is a restricted DAWproject adapter for locally produced projects with aligned dry audio tracks at zero. The independent reader checks transport, track to media references, metadata XML, clip placement, the sidecar and SHA-256 integrity. Loop boundaries are sample indices in voxa/dpr.json consumed by this runner. A generic DAW may ignore them. No claim of DAWproject schema certification, native Forge desktop execution, third-party desktop compatibility, plug-in support or real-time performance. The JUCE-based DawDreamer host runs separately from the Voxa product environment. Review GPLv3 obligations before distributing any integration.

## Measurement design

1. Verify each original by SHA-256. Decode the entire file to stereo 44.1 kHz float32 with FFmpeg. Export the project, reopen the ZIP and parse the XML. Read the embedded float WAV using libsndfile. Compare to the decoded input. Equality is relative to that PCM reference, not compressed bits or the source sample rate.
2. Repeat with a 512-frame offline audio graph after import, then through the same host for each two-cycle loop. Request one extra block, require a silent tail and trim the guard. Check frame counts and exact samples in both cycles after WAV reimport. The second pass must reproduce the complete first-pass JSON including PCM and bounce hashes. Archives are ephemeral to bound storage.
3. Reuse the frozen Beta 4 clock. Use the first, middle and last distinct eligible starts from the estimated downbeats. Require eight bars of detected beats and every interval strictly between half and 1.5 times the implied project period. Do not synthesize timing at zero. Count an end as matched when it is also a predicted downbeat. These checks do not establish ground truth. Keep fallback tracks visible. Unknown meter defaults to 4/4 for transport only, with no loops permitted. No independent tempo map is inferred.
4. The project uses the median interbeat interval, rounded to 0.01 BPM. Signed drift in events.json is actual loop length less the project grid duration in milliseconds. Step is the maximum absolute raw sample jump across the join. Neither is an audible-fault label. The runner applies no crossfade, snapping or warp.
5. **Exploratory comparison**, added after inspecting early returns. Evaluate first eligible loop duration against two fixed tempi estimated only from subsequent beats beyond that loop. Compare the median single interval with the median duration per beat of overlapping eight-bar spans without large gaps. Both use the same 0.01 BPM precision. Exclude recordings lacking a subsequent valid span from this pair only. The original detector saw the full audio. This comparison measures internal consistency, not accuracy against musician labels. The long estimate was not substituted into exported projects or scores.
6. Separately reopen 13 synthetic six-bus projects. Verify the known linear sum after rendering each bus and reduce bass by 3 dB for eight bars. Check gain and sample identity after restoration. The test applies gain in the offline runner. It does not test automation import. No provider receives native stem credit.

## Reproduction

Run in an isolated Linux Python 3.12 offline lab environment with FFmpeg 7.1.5, the previously collected release/mixes and refs under the parent directory, and the Voxa checkout beside this repository. The fixtures are the outputs of groundtruth.run. Use new output directories. Only load trusted source checkouts.

```sh
python -m pip install -r alpha/requirements.txt soundfile==0.14.0 dawdreamer==0.9.0
export OPENBLAS_NUM_THREADS=1
sha256sum -c beta5/inputs.sha256
PYTHONPATH=../forge5 python -m unittest beta5.test_engine
python -m beta5.run .. ../forge5 ../direct
python -m beta5.run .. ../forge5 ../juce host
python -m beta5.report ../direct ../juce ../verified
python -m beta5.calibrate ../gt2 ../forge5 ../controls
```

For private manual cross-checks run `python -m beta5.session .. ../forge5 SHA ../track.dawproject` using an input digest from tracks.csv. Re-run with a fresh project path and `--bounce path/to/dry.wav` to compare a full-length dry stereo return. Disable normalization, warp and dither. Never commit generated music or participant material.

Beta 5.0 produces engineering evidence. It makes no changes to Core, DPR-C, ranks or the expansion protocol. Stretch, transpose, human repair cost and producer judgments remain separate experiments.
