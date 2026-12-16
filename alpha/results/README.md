# DPR-100 Alpha 1 • 162-track research run

We evaluated the complete [v2.3-162songs release](https://github.com/sambawy01/dpr-100/releases/tag/v2.3-162songs). The primary analysis includes all 18 deliveries per model, including the five under 110 seconds. See [protocol and replay instructions](../README.md) and the [input inventory](../../pilot/v23-162.json). The scoring rules were fixed at 31b4bb4. A synthetic test then caught a bias in estimating tempo across gaps. We corrected that estimator before aggregation and verified the final timing fields against cached inference for all tracks. The eight tests passed. No weights were adjusted after ranking.

| Model | Conditioned v2.3 | Old rank | Core Alpha | New rank | Bootstrap 95% range |
|---|---:|---:|---:|---:|---:|
| ElevenLabs Music 2.5 | 64.00 | 1 | 89.72 | 1 | 87.24–91.63 |
| Lyria 3.5 | 46.27 | 8 | 89.18 | 2 | 87.29–90.62 |
| ACE-Step 1.5 XL | 57.90 | 2 | 88.08 | 3 | 85.53–90.41 |
| YuE2-3B | 54.36 | 4= | 87.72 | 4 | 83.76–91.33 |
| Lyria 4 | 55.30 | 3 | 87.22 | 5 | 85.73–88.76 |
| HeartMuLa 3B | 44.49 | 9 | 86.43 | 6 | 83.12–88.92 |
| Suno 6.1 | 54.36 | 4= | 83.65 | 7 | 81.25–86.29 |
| MiniMax Music 3 | 48.81 | 7 | 83.01 | 8 | 79.97–85.90 |
| DiffRhythm 2 | 51.21 | 6 | 81.44 | 9 | 74.42–86.78 |

The mean ElevenLabs advantage over Lyria 3.5 was 0.5455 points, with a paired percentile interval of −2.50 to +3.28. Omitting hip-hop/R&B gave Lyria 3.5 the lead. Excluding short songs preserved the ordering. Removing performance preserved the winner. Removing timing put ACE-Step first, removing arrangement put Lyria 4 first and removing signal put Lyria 3.5 first. No firm winner is established.

Lyria 3.5 gained under an internally fitted grid and key-independent scoring. Its 18.26/20 timing and 11.04/15 arrangement coexist with poor requested-key accuracy in v2.3. Lyria 4 led timing at 19.93 but scored 7.51 on arrangement. Inspect these two models against human section labels before drawing conclusions about song form. Four DiffRhythm tracks have weak downbeat regularity, including every funk take. One MiniMax track has low beat coverage. The missing filtered DiffRhythm mean in subsets.csv is intentional because an entire brief would be absent. Omitting funk for every model moves DiffRhythm to seventh.

## Limits and next calibration work

- Exactly 108 tracks reached 12/12 mixing, 60 reached 15/15 signal, and 144 reached 80 overall. Retire the old pass boundary. Calibrate against human sessions and known damage before publishing grades.
- Treat the 648 transforms and 21,476 cut trials as repeated diagnostics within 162 tracks. Only six distinct briefs were tested. Format varies by model. Interpret performance as a mixed-source proxy.
- Recheck flagged beat timelines by hand. Evaluate phrase and downbeat annotations, adverse synthetic fixtures and independent producer repair times on new briefs before selecting new weights.

[Model and pillar means](ranking.csv) · [All tracks](tracks.csv) · [Raw measurements](measurements.json) · [Brief means](by_brief.csv) · [Omit a brief](exclude_brief.csv) · [Omit a pillar](exclude_pillar.csv) · [Filtered comparisons](subsets.csv) · [Paired contrasts](contrasts.csv)
