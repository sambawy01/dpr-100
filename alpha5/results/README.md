# Alpha 5 • matched development study

[Method](../README.md) · [Comparison and ablations](comparison.csv) · [Paired differences](contrasts.csv) · [Per track](tracks.csv) · [Evidence](evidence.json)

All 162 original files were hash checked and decoded for the two changed measurements. The [locked baseline](../baseline.sha256) supplies the other five pillars and unchanged control evidence. Means are over six briefs with three takes each. All movements reflect measurement changes on identical music. Read each endpoint independently.

| Model | Core rank A4 → A5 | Core A4 | Core A5 | DPR-C rank | DPR-C |
|---|---:|---:|---:|---:|---:|
| ElevenLabs Music 2.5 | 1 → 1 | 88.35 | 93.90 | 1 | 74.22 |
| Lyria 4 | 2 → 2 | 87.09 | 93.57 | 3 | 70.65 |
| HeartMuLa 3B | 4 → 3 | 86.11 | 92.28 | 9 | 43.08 |
| Lyria 3.5 | 5 → 4 | 85.99 | 91.25 | 7 | 53.36 |
| YuE2-3B | 6 → 5 | 85.35 | 89.80 | 5 | 58.94 |
| ACE-Step 1.5 XL | 3 → 6 | 86.24 | 88.88 | 2 | 71.98 |
| Suno 6.1 | 7 → 7 | 84.37 | 88.19 | 4 | 67.20 |
| MiniMax Music 3 | 8 → 8 | 80.54 | 87.06 | 8 | 52.39 |
| DiffRhythm 2 | 9 → 9 | 75.53 | 79.35 | 6 | 54.23 |

ElevenLabs leads Lyria 4 by 0.33 points (paired 95% interval −1.47 to +1.63). Lyria 4 leads ACE-Step by 4.69 (+2.33 to +7.44). Lyria 3.5 leads ACE-Step by 2.37 (−1.31 to +5.49). Changing only the pitch estimator also places ACE-Step sixth. Its harmony gain is 2.21 points against HeartMuLa's 5.58. No causal attribution to the amount of vibrato in specific models is possible.

## Regression checks

- All 27 original aesthetic pairs and all ten vibrato comparisons pass the two-point [screen](neutrality.csv). On the six former failures the largest absolute swing falls from 8.25 to 0.74. [Random pitch variation](modulation.csv) still loses points. On [real backgrounds](overlay.csv), 158 of 162 paired synthetic lead substitutions stayed within two points on the two affected pillars. Median change was −0.05 and the range was −3.02 to +2.72.
- [Controlled lead gaps](holes.csv) at 10–50 ms were localized in every case at the tested 220 and 284 Hz separations, including backing twice as loud. At 10 Hz separation all nonzero backing levels hid the interruptions. At 5 ms only unaccompanied cuts were recovered. These are deterministic examples.
- [Digital cuts in real excerpts](challenge.csv) yielded 143, 152, 155 and 149 hits out of 162 for 5, 10, 20 and 50 ms respectively. No matching timestamps were flagged on originals. Overall 599/648 (92.4%) falls below the proposed 95% target. This does not estimate false positives across entire unannotated songs.
- On the unchanged panel 144 recordings reached ten continuity points. The remaining 18 had a single narrow candidate each. No broadband gaps were flagged. Omitting continuity and rescaling preserves the rank order. The strong ceiling and four overlay failures preclude claims of general neutrality or calibrated production readiness. Keep the event timestamps for blinded review on fresh recordings before applying grade thresholds.
