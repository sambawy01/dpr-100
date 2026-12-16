# Alpha 6 • 162 delivered stereo mixes

[Method](../README.md) · [Main and alternate scores](comparison.csv) · [Tracks](tracks.csv) · [Event times](evidence.json) · [Paired contrasts](contrasts.csv) · [Single-pillar omissions](omit.csv)

Nine models, six shared briefs, three takes each. These are development results. The primary comparison scores the original delivery. The alternate prepared column uses identical geometric aggregation with the previously selected corrections and operation charges. Control scores retain Alpha 5 coverage.

| Model | Core rank 5 → 6 | Alpha 5 | Alpha 6 | Prepared | DPR-C |
|---|---:|---:|---:|---:|---:|
| ElevenLabs Music 2.5 | 1 → 1 | 93.90 | 93.31 | 93.31 | 74.22 |
| HeartMuLa 3B | 3 → 2 | 92.28 | 91.36 | 91.64 | 43.08 |
| Lyria 4 | 2 → 3 | 93.57 | 90.69 | 93.32 | 70.65 |
| Lyria 3.5 | 4 → 4 | 91.25 | 88.12 | 90.83 | 53.36 |
| YuE2-3B | 5 → 5 | 89.80 | 88.09 | 88.41 | 58.94 |
| ACE-Step 1.5 XL | 6 → 6 | 88.88 | 87.10 | 88.12 | 71.98 |
| Suno 6.1 | 7 → 7 | 88.19 | 86.47 | 86.92 | 67.20 |
| MiniMax Music 3 | 8 → 8 | 87.06 | 84.12 | 85.26 | 52.39 |
| DiffRhythm 2 | 9 → 9 | 79.35 | 68.55 | 70.85 | 54.23 |

## Reading the changes

The mean of individual tracks moves from 89.37 to 88.35 after removing the repair allowance, to 88.30 with new continuity, and to 86.42 with geometric aggregation. Tracks at 90 or higher drop from 98 to 82. This change in policy has no human calibration. The geometric mean is particularly sensitive to DiffRhythm's low translation score (2.04 of 12). HeartMuLa already passes Lyria 4 when removing repair credit alone. The paired difference between them is +0.67 with exploratory 95% interval −3.47 to +3.27. ElevenLabs leads HeartMuLa by 1.95 (−0.21 to +5.16). Lyria 3.5 leads ACE-Step by 1.02 (−3.20 to +4.98). Removing continuity swaps Lyria 3.5 and YuE2.

[Ceiling audit](distribution.csv). Exact continuity maxima drop from 144 to 68 and displayed maxima from 145 to 99. The remaining ceiling is material. 138 are at least 9.90 out of 10 and the median is 9.9994. This pillar is most useful as an event screen. Further grading requires independent review of flagged and unflagged audio.

## Lab outcomes

- [Localization](localization.csv) and [trial rows](challenge.csv). Alpha 6 found 641/648 evenly spaced cuts versus 599/648 previously, and 646/648 randomized cuts versus 615/648. Only 21 of the evenly spaced cuts incurred penalties because of the periodicity safeguard. All 646 localized random cuts incurred penalties. Never substitute localization for scoring sensitivity. One matched original timestamp out of 648 in the randomized panel and zero in the fixed panel contained a candidate.
- At the same random locations, 12, 18 and 24 dB attenuations were localized in 491, 624 and 642 of 648 cases. [Attenuation curves](attenuation.csv) show how an intentionally gated pattern can have the same samples as periodic digital loss. The score cannot infer intent.
- [Neutrality](neutrality.csv). The rejected candidate (bef5fb2) missed seven of 46 scorable comparisons. After revision all 27 original musical pairs, ten vibrato pairs, 18 new-root pairs and nine scorable effects pairs stayed within ±2 points. Three strong tremolo variants yielded insufficient sustained pitch evidence. Counting only scored pairs gives 64/64. Across the complete suite 64/67 were verified. The three abstentions need further work.
- The revised rule and extra synthetic examples are engineering checks. The same six prompts informed design, so a fresh corpus and logged producer work remain necessary. No evidence here establishes industry readiness or an objective meaning for any grade.
