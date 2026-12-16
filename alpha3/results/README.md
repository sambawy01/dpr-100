# DPR-100 v3 Alpha 3 pilot results

Nine models × six briefs × three takes. All 162 recordings in the [release inventory](../../pilot/v23-162.json) are included. The [method](../README.md) uses the Alpha 2 measurements, new repair trials and full-song control analysis. The scoring code was frozen at `5dc6f70`. Scores are means out of 100. Core assesses technical readiness with an allowance for inexpensive repairs. DPR-C assesses adherence to the brief on the original delivery. Read them separately.

| System | Core rank, A2 → A3 | Alpha 2 | Alpha 3 | DPR-C rank | DPR-C |
|---|---:|---:|---:|---:|---:|
| ElevenLabs Music 2.5 | 1 → 1 | 90.79 | 90.79 | 1 | 72.34 |
| HeartMuLa 3B | 2 → 2 | 89.70 | 89.93 | 9 | 43.30 |
| Lyria 4 | 4 → 3 | 86.70 | 89.11 | 3 | 69.35 |
| Lyria 3.5 | 6 → 4 | 85.29 | 87.81 | 6 | 55.11 |
| YuE2-3B | 3 → 5 | 87.40 | 87.71 | 5 | 57.37 |
| ACE-Step 1.5 XL | 5 → 6 | 86.66 | 87.52 | 2 | 71.29 |
| Suno 6.1 | 7 → 7 | 84.81 | 85.20 | 4 | 64.26 |
| MiniMax Music 3 | 8 → 8 | 82.64 | 83.65 | 8 | 51.35 |
| DiffRhythm 2 | 9 → 9 | 75.74 | 77.17 | 7 | 53.87 |

## What moved

The option to keep the original means no track can lose points. A correction paid for itself on 79 tracks. The selected plans include 65 waveform treatments, 13 timing maps and 11 low-frequency stereo adjustments, with some overlap. Only the waveform trials were rendered on audio copies.

Both Lyria models gained from DC correction on all 18 deliveries each, with peak gain adjustments on 35 of the 36. Waveform treatment alone explains Lyria 4's entire gain and brings Lyria 3.5 to 87.69. The latter also gained from one timing map. The three highest Core means keep their order at half and double the assumed price. Doubling the price moves Lyria 3.5 back to sixth at 86.64, behind YuE2 at 87.50 and ACE-Step at 86.93.

ElevenLabs stays first on Core when any one brief is removed. Its lead over HeartMuLa is 0.86 points with a paired 95% bootstrap interval of −1.52 to +3.70. Lyria 3.5 leads ACE-Step by 0.29 on Core (−3.32 to +3.57). The control result is much clearer. ACE-Step leads Lyria 3.5 by 16.19 (+10.72 to +21.30). Lyria 4 leads Lyria 3.5 by 14.24 on controls (+8.44 to +20.23). Gaps use unrounded means. These are exploratory intervals based on only six briefs.

## What DPR-C can distinguish

The intended brief scored highest for 138 of 162 recordings (85.2%). The mean across intended briefs was 59.80 vs 35.94 across the 810 alternatives. Tempo contributed 9.93 points to that separation. Most of the remaining difference came from arrangement, key and lyrics. Meter and duration are common targets. Production contributed only 0.01 points of separation and chord matching only 0.61. These controls need more varied targets and independent annotations. Correct retrieval of an entire brief does not validate its individual components.

ElevenLabs leads ACE-Step by 1.04 on DPR-C (−5.09 to +7.05). ElevenLabs leads in recognized lyrics and arrangement cues, while ACE-Step has more exact key matches (12 vs 6) and meets the duration tolerance on all 18. Excluding lyrics and arrangement and rescaling the remaining 75 points gives ACE-Step 79.04 and ElevenLabs 72.98. HeartMuLa, second on Core, has one detected tempo hit and zero exact key hits. The audio alone cannot establish which controls each service received.

## Audit files

- [Model comparison](comparison.csv), [track scores](tracks.csv), [repair plans and diagnostics](evidence.json), [reference workloads](calibration.csv) and [all 972 control comparisons](cross_brief.csv).
- [Core summary](alpha3.csv), [by brief](alpha3_brief.csv), [paired differences](alpha3_contrasts.csv) and [single-pillar omissions](alpha3_omit.csv).
- [DPR-C summary](dpr_c.csv), [by brief](dpr_c_brief.csv), [paired differences](dpr_c_contrasts.csv) and [single-component omissions](dpr_c_omit.csv).
- [Sensitivity](sensitivity.csv) includes cheap and expensive edits, waveform only, and four alternate sets of controls. All omission scores use a 100-point scale.

For confirmation, log actual DAW repair time and blinded acceptance, preserve generation settings, annotate control targets independently, and vary one control at a time on held-out briefs. The present pilot estimates effort in operations and measures adherence as delivered.
