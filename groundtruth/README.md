# DPR-100 ground-truth lab 0.1

[Technical audit and Forge integration priorities](TEMPU-AUDIT.md) · [Raw observations](results/) · [Proposed Beta 5 DAW validation plan](BETA5-PLAN.md)

A synthetic diagnostic suite for the Beta 4 grid, Alpha 7 continuity and pitch components and Alpha 2 stereo translation. No model submissions, professional references, source masks, leaderboard scores or producer judgments enter this suite. It does not validate all seven pillars or measure DAW repair time.

## Experiment

A seeded Python generator specifies intended notes, changes and durations. An external, pinned TEMPU checkout applies the plan and writes type-1 MIDI. An independent Mido reader checks each note and the transport against the original plan. A separate oscillator and noise renderer writes six aligned float32 stereo buses and their linear reference at 44.1 kHz. It never reads detector estimates. Time is rounded to MIDI ticks, then to samples using the integer MIDI microseconds per quarter. The synth uses intent velocities before MIDI quantization. The MIDI and audio share the event schedule, not a sound bank.

The four 16-bar designs at 90, 120 and 150 BPM have straight drums, held harmony, swung subdivisions or broken kicks. All use offbeat bass. One 80-bar, 160-second extension checks long processing. It exceeds TEMPU’s single synth-pattern duration and is a MIDI and Python render test only. This is one family of related material. The long example is a repeated arrangement. Counting each perturbation as an independent song would misstate the evidence.

Each directory contains plan.json, session.json, notes.mid, mix.wav, splice.wav, six instrument files, unchanged.json and truth.json. Truth includes SHA-256, zero-based beat and downbeat samples, chord pitches by bar and note rows [instrument, start sample, exclusive end sample, MIDI pitch, MIDI velocity]. These timestamps describe the score, not an acoustic onset threshold. The splice map shifts every sample from insert_at onward by insert_samples. Cuts replace exactly the given range with zero. Stereo trials use the first 12 seconds. Tone trials use independent eight-second 12 kHz sine waves.

## Observations

- **Integrity.** 13 projects, 78 source buses, 5,392 checked notes and 1,088 beats. Every mix exactly equaled its six reloaded float32 stems summed in fixed order. Each was checked before any processing. A PCM16 DAWproject example is separate from this float null test.
- **Timing.** One-to-one F1 uses ±70 ms, averaged per render. No anchors means zero bar F1. Clean beat F1 was 0.954, bar F1 0.746. Coverage was 10/13. Straight, held and swung cases all received 20/20. A 140 ms silent splice lowered all ten eligible scores to a mean of 17.485. Beat F1 actually increased to 0.988 because the broken 150 BPM case changed pulse interpretation. F1 measures agreement with the shifted labels, not defect severity. A ceiling on these simple controls cannot demonstrate aesthetic neutrality.
- **Phase.** All three broken patterns lacked timing scores and anchors. At 90 and 120 BPM, beat F1 was 0.992 despite phase conflict. At 150 BPM it was 0.488 with ensemble abstention. Confidence in grid.csv is upstream of phase adjudication. Preserve both. Test the phase veto against independently varied bass placement, kick density and meter before changing any score.
- **Continuity.** The broad event branch alone uses a 12 kHz polyphase conversion and positive cost units. No narrow-band events are supplied. Match requires correct channel and start within 5 ms. On the original 52 cuts it found 25 with correct channel. All 26 joint cuts had a nearby event but none were attributed correctly. The injection 60 ms after the midpoint repeats the same attack context. Treat this as a targeted failure reproduction. In one trace resampling left just one channel passing the digital shoulder test. A single-channel digital candidate outranked joint contrast. The 13 clean renders also produced 297 positive-cost events, including natural envelope minima and rests.
- **Exploratory fix.** At original sample rate, exact-zero runs with active shoulders recovered all 52 cuts and also marked 259 clean rests. A recurrence veto suppresses runs of four similarly spaced and sized gaps. On a second challenge with seed 8751, durations 353, 662 and 1,323 samples crossed with L, R and both at randomized positions, the baseline matched 111/117 with 297 clean flags. The candidate matched 117/117 even with exact start, duration and channel required, with zero clean flags. This is development data using the same 13 mixes. Exact-zero detection fails by design on dither and nonzero attenuation. The veto can hide recurring real faults. A single intentional mute can be acoustically identical to a defect. Keep this diagnostic outside scores.
- **Pitch.** 18 combinations of three fundamentals, 0/5.5/24 Hz modulation at up to ±40 cents and 0/60% tremolo at 6 Hz. All six 220 Hz pure tones lacked evidence. The first retained bin (52 at 12 kHz/2048) is about 305 Hz. Real bass can still supply upper partials. At 330/440 Hz the steady and vibrato cases scored at least 14.93/15, fast modulation 9.98–10.09. Fast modulation is a probe, not an aesthetic fault. No claim about chord correctness follows from this pitch statistic.
- **Stereo.** The cancellation statistic stayed at 0 dB for unmodified and half-gain right channels. Right-channel inversion gave 35.55–39.98 dB of excess cancellation. These are strong endpoint tests only.

## Reproduce from the DPR repository root

Use Python 3.12, Node 24, Git, FFmpeg 7.1.5 and the two verified ONNX files from alpha/README.md. CPU execution suffices. Allow approximately 2 GB for generated data. Keep the checkout and outputs separate. Run only reviewed sources.

```sh
python -m pip install -r alpha/requirements.txt mido==1.3.3 essentia==2.1b6.dev1389 six==1.17.0
git clone https://github.com/ethanplusai/tempu.git ../tempu-audit
git -C ../tempu-audit checkout --detach 30b81185da39c87d1b498473236b59e3468a1276
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 TEMPU_ROOT=../tempu-audit
python -m unittest groundtruth.test_lab -v
python -m groundtruth.run "$TEMPU_ROOT" ../models ../gt-run
python -m groundtruth.digital ../gt-run
python -m groundtruth.compare ../gt-run
python -m groundtruth.verify ../gt-run
# Optional licensed Voxa checkout containing revision 557ced6
python -m groundtruth.forge ../voxa-app ../gt-run/straight-120-16
```

Results include per-event predictions, source hashes, raw controls, channel errors and missing observations. verify rechecks saved MIDI, source sums, hashes, splice audio and F1. It does not rerun inference. Run the full sequence for regeneration. Platform-specific floating point and serialization can change file hashes. Never optimize thresholds against these rows and then describe them as held-out validation.

## Before a scoring change

Freeze the proposed detector and metrics first. Reserve unseen arrangements, synthesis engines and real session exports for evaluation. Cross meter and tempo maps with offbeat bass, fills, kick omissions, pickups and intentional mutes. Include smooth and abrupt gates, lossy codecs, nonzero gaps and recurrent faults. Compare per-arrangement paired recall, channel accuracy, false events per minute and coverage, with uncertainty clustered by independent composition. Have blinded producers independently mark intent, severity and repair time before revealing injections. Report disagreement. Neither participant should rate their own arrangement as independent evidence.
