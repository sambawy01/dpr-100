# DPR-100 v3 Beta 4 • Phase and downbeats

Beta 3 baseline is 9f2c431 (v3-beta3-baseline). The manifest pins the previous release. Preliminary estimator 15d4f8b was run before the dominant offbeat challenge was added. Revision 7a6a212 vetoes a shift when the original pulse carries a consistent bar accent. The second run preserved the first comparison. All tests here are development evidence.

## Full mixes

The CPU pass verified hashes and decoded 162 AI tracks and 39 catalog references. It reused Beta 3 consensus events, flux and confidence, Beta 2 neural downbeat peaks and the six unchanged pillar measurements. All seven pillars enter Core. DPR-C stays separate. No source separation, new neural inference, professional ratings or GPU execution were needed.

| Model | Rank in both | Beta 3 | Beta 4 | Bar proposals / 18 | Carried / 18 |
|---|---:|---:|---:|---:|---:|
| ElevenLabs Music 2.5 | 1 | 92.74 | 92.74 | 15 | 1 |
| HeartMuLa 3B | 2 | 91.29 | 91.29 | 15 | 0 |
| Lyria 4 | 3 | 90.55 | 90.55 | 18 | 0 |
| YuE2-3B | 4 | 90.40 | 90.40 | 16 | 3 |
| Lyria 3.5 | 5 | 88.54 | 88.54 | 13 | 1 |
| ACE-Step 1.5 XL | 6 | 87.92 | 87.92 | 6 | 2 |
| MiniMax Music 3 | 7 | 87.57 | 87.57 | 13 | 0 |
| Suno 6.1 | 8 | 87.07 | 87.07 | 18 | 3 |
| DiffRhythm 2 | 9 | 68.70 | 68.70 | 8 | 3 |

Only one Core score moved (+0.0121 for MiniMax, +0.000673 model mean). Suno's shifted grid was unscored because the original ensemble abstained. Timing carryovers total 13 AI and 12 catalog recordings. Reference win rates use equal artist weights. The 10,000-draw paired brief bootstrap independently samples takes per model, conditional on carryovers. Seven of eight adjacent 95% intervals span zero. Only Suno over DiffRhythm excludes zero (+11.11 to +26.69). Check results/contrasts.csv. Six briefs cannot resolve close positions.

## Decisions and limits

- At 10 ms resolution, compare low-frequency (35–90 Hz) energy before and after a beat and its midpoint. Require rises of 2 dB on at least 70% of positions with 45 percentage points of separation in each half. A change needs a matching fixed half-period test and median broadband power ratio above 1.12 in both halves. Retain the original phase on conflicting accent evidence and withhold anchors. A constant offset preserves timing errors except for boundary clipping. No automatic reward for a strong kick. Of 162 tracks, 20 supported the original grid, two shifted, and 140 remained unresolved by this check.
- Infer beat numbers across gaps. Test all rotations of three and four beats. In both halves require a 2 dB median accent margin or at least three neural votes with 80% purity and 50% coverage. Reject multiple candidates. For neural-only decisions export only matched beats. Of 122 AI bar proposals, 99 rely solely on neural evidence, 20 have both and three use accents alone. Forty abstain. The 39 references yield 19 proposals. See results/events.json for candidate seconds, keyed by recording SHA-256. Beats remain provisional even if no downbeat is selected.
- Core = 100 × product of (pillar / budget) raised to (budget / 100). Timing retains 20 points and the Beta 2 adaptive clock for the 4/4 briefs. Bar anchors are diagnostics until repair-time evidence supports scoring them. Unknown phase does not establish correct placement. Changing meters, dominant syncopation and long gaps can still defeat global inference.
- At ±70 ms with one-to-one matching, the 28 legacy fixtures improve from 0 to 0.980 mean beat F1. The other 48 stay at 0.978. Their raw neural downbeat F1 of 0.403 becomes 0.939 with abstentions counted as zero (47 proposals). Legacy bar labels are excluded because their accents do not identify bar one. The 70 additional supplied-grid challenges include pickups, equal accents, phase flips and offbeat bass. All 14 dominant offbeat trials originally flipped. The revision preserved all 14 pulses and abstained on their bars. These related synthetic variants cannot establish accuracy on commercial music.

## Producer pilot

Each listener has 18 common full songs, two per model and three per brief, plus three hidden repeats with independent codes and order. The selection intentionally includes both phase changes and at least three bar abstentions. This is a diagnostic sample. Keep the key apart from participants. Lock both forms before decoding. Report recognition and repeat consistency separately. Treat the founder as an informed rater. Ali's judgments must be collected independently.

For each listener compare the two consecutive pulse and bar marks to each candidate grid at ±70 ms, counting only clear annotations and reporting coverage separately. Check the spacing and metrical level. Report agreement on jointly clear items, readiness differences and capped active seconds with unfinished counts. Compare Beta 3 pulse and raw neural downbeats to Beta 4 on the same annotations. Exclude repeats from primary summaries. Show sensitivity excluding recognized songs. Avoid inference about model ranking from two tracks each.

## Replay

Run at repository root with the previous environments and private audio, Beta 3 raw evidence and lab caches available. The panel command needs a new output directory and generates a new private random key.

```
python -m beta4.features .. ../b4raw
python -m beta4.lab .. ../b4raw beta4/results
python -m beta4.stress
python -m beta4.report ../b3raw ../b4raw beta4/results
python -m beta4.panel ../panel-b1 ../panel-b4-new
python -m unittest discover -s tests -v
```
