# Alpha 2 pilot results

All 162 audio files were re-read and hash checked. The full pass produced 324 source estimates and 58,990 candidate crossfade tests. See [protocol](../README.md) for the four cached Alpha 1 measurements used per recording (beat timeline including downbeats, peak, DC level, and transformation results). Every pillar was rescored. The implementation was frozen at fe36b65. The old leaderboard and audio are unchanged.

| System | Alpha 1 rank | Alpha 2 rank | Mean | 95% bootstrap range |
|---|---:|---:|---:|---:|
| ElevenLabs Music 2.5 | 1 | 1 | 90.79 | 87.50–93.42 |
| HeartMuLa 3B | 6 | 2 | 89.70 | 85.29–92.60 |
| YuE2-3B | 4 | 3 | 87.40 | 82.80–91.54 |
| Lyria 4 | 5 | 4 | 86.70 | 85.33–88.31 |
| ACE-Step 1.5 XL | 3 | 5 | 86.66 | 83.72–89.44 |
| Lyria 3.5 | 2 | 6 | 85.29 | 82.37–87.66 |
| Suno 6.1 | 7 | 7 | 84.81 | 82.24–87.44 |
| MiniMax Music 3 | 8 | 8 | 82.64 | 79.27–85.89 |
| DiffRhythm 2 | 9 | 9 | 75.74 | 68.21–82.25 |

ElevenLabs led every leave-one-brief-out panel, with HeartMuLa second. Their paired gap was 1.09 points (−1.33 to 3.91). HeartMuLa matched just one of 18 requested tempos under the new estimator. Its Core result concerns internal production properties. Omitting the five short deliveries preserved the order. Four DiffRhythm takes and one MiniMax take had uncertain clocks. Screening them loses the entire DiffRhythm funk cell.

Changing only structure in Alpha 1 would put Lyria 4 first, ElevenLabs second and Lyria 3.5 third. The old contrast penalty particularly affected Lyria 4. In the complete Alpha 2 run the gap between Lyria 4 and ACE-Step is 0.044 points (−3.27 to 3.19). Lyria 4 leads Lyria 3.5 by 1.42 (−0.72 to 3.96). ACE-Step leads Lyria 3.5 by 1.38 (−2.34 to 5.21). All three intervals include zero.

Both Lyria systems lost about 2.51 points to DC and a further 0.91–0.94 to peak risk. Removing those two deductions for everyone, keeping all other terms frozen, places Lyria 4 second and Lyria 3.5 fourth. This is a score sensitivity calculation, not a repaired-audio measurement. Validate weights against actual time to correct these hazards. Removing timing instead places Suno first. DiffRhythm lost 8.05 points in mix versus Alpha 1 under the stronger mono translation check. Removing mix entirely puts it eighth.

Mix ceiling counts fell from 108 to zero. Timing still gives 81 tracks at least 99% of its maximum, and 54 songs reach perfect structural scores. A score of 15 on structure means no detected structural repair cost under the tested conditions. It cannot certify a musically complete arrangement. Calibrate on new briefs and blinded repair tasks before setting pass thresholds.

[Rank and pillars](ranking.csv) · [Changes by pillar](changes.csv) · [Track results](tracks.csv) · [Raw evidence](measurements.json) · [Brief means](brief.csv) · [Paired contrasts](contrasts.csv) · [Leave one brief out](omit_brief.csv) · [Pillar sensitivity](omit_pillar.csv) · [Structure swap](replace_a1_structure_only.csv) · [Signal sensitivity](signal_sensitivity.csv) · [Subsets](subsets.csv) · [Controls](controls.csv) · [Ceilings](ceilings.csv)
