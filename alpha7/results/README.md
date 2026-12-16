# Alpha 7 • paired development results

[Method](../README.md) · [Rank and sensitivity tables](comparison.csv) · [Track panel](tracks.csv) · [Contrast intervals](contrasts.csv) · [Continuity and pitch evidence](evidence.json)

The nine positions are unchanged across all 162 recordings. This is one development panel with six 4/4 briefs and three takes per model per brief. As-delivered scores use the same weights and geometric formula as Alpha 6. Changes reflect detector behavior on identical songs.

| Rank | Model | Alpha 6 | Alpha 7 | Change | DPR-C |
|---:|---|---:|---:|---:|---:|
|1| ElevenLabs Music 2.5 |93.31|92.73|−0.58|74.22|
|2| HeartMuLa 3B |91.36|91.18|−0.18|43.08|
|3| Lyria 4 |90.69|90.52|−0.17|70.65|
|4| Lyria 3.5 |88.12|87.98|−0.14|53.36|
|5| YuE2-3B |88.09|87.65|−0.44|58.94|
|6| ACE-Step 1.5 XL |87.10|87.06|−0.04|71.98|
|7| Suno 6.1 |86.47|86.29|−0.17|67.20|
|8| MiniMax Music 3 |84.12|83.57|−0.56|52.39|
|9| DiffRhythm 2 |68.55|68.47|−0.07|54.23|

The deltas use unrounded means. Changing only pitch support, changing only continuity, removing continuity, and including or excluding periodic candidates all leave the order unchanged. Excluding pitch swaps HeartMuLa and Lyria 4. Using additive scoring swaps Lyria 3.5 and YuE2. Paired 95% intervals include zero for ElevenLabs minus HeartMuLa (+1.55, −0.52 to +4.71), HeartMuLa minus Lyria 4 (+0.65, −3.48 to +3.23) and Lyria 3.5 minus ACE-Step (+0.92, −3.32 to +4.93). Only a wider independent study could establish general superiority.

## Validation evidence

[Distribution](distribution.csv). Exact perfect continuity falls from 68 to 55, displayed perfect from 99 to 56 and scores at least 9.90 from 138 to 93. The remaining concentration is substantial. A lower score does not prove damage in unannotated music.

[Matched challenge](localization.csv). Each condition has 648 known targets. Counts below require positive penalty evidence within 12 ms. The number of trials does not represent independent songs.

| Injection | Alpha 6 | Alpha 7 |
|---|---:|---:|
| Regular times, variable length |21|648|
| Regular times, same length |27|648|
| Irregular times |646|648|
| Alternating left/right |6|648|
| 12 dB attenuation |491|491|
| 18 dB attenuation |624|624|
| 24 dB attenuation |642|642|
| Extra MP3 round trip |21|632|

See [raw injections](challenge.csv) and [codec test](codec.csv). On the unaltered timestamps common to the fixed test there were no coincidences. Two equal-width control timestamps and one randomized timestamp coincided with existing candidates. This does not measure false positive rates on whole songs. A deliberately chopped performance over changing backing and a periodic digital failure can sound identical. Human verification is particularly important for unilateral dips and rhythmic effects.

## Tremolo and stability

[Neutrality](neutrality.csv). All 73 paired comparisons met the two-point tolerance, including 27 musical variants, 10 vibrato cases, 18 additional root variants, 12 effects and six combined vibrato/tremolo pairs. Fifteen reference rows are excluded. The three previously unscorable strong tremolo shifts were +0.03, +0.58 and −0.41 points. The first Alpha 7 run (2bcae3e) mistook two deep modulations for gaps, lowering Core by 21.43 and 18.25. Measuring the slopes outside recurrent troughs reduced those differences to +0.45 and +0.18. These particular cases informed the fix.

[Envelope controls](envelopes.csv). Both fixed and jittered hard interruptions received penalties for all 780 injected targets. Six of eight smooth full-depth cycles tested on independent synthetic beds received no penalty. Both 322 ms cycles had residual false alarms, losing 1.10 and 1.55 continuity points. The smooth-fade guard relies on enough repeated candidates. [Motion control](pitch.csv) shows increasing random jitter still reduces the pitch score during strong amplitude modulation.

[Real-background exercise](tremolo.csv). Of 162 twelve-second excerpts, 161 had enough pitch evidence before modulation. After modulation Alpha 6 could compare 84 pairs and Alpha 7 could compare 161. On the 84 jointly scorable pairs the mean absolute pitch-score movement fell from 0.69 to 0.20 points. The unscorable excerpt was DiffRhythm hip-hop take 1. It lacked sustained pitch evidence even without the effect. The combined pitch and continuity contribution moved by at most two points for 160 of 161 pairs. MiniMax funk take 1 gained 4.32 points because gain modulation concealed continuity evidence and changed the pitch estimate. These are contributions out of 25, separate from the seven-pillar Core screen. All 162 full tracks have valid scores.

The panel is useful for engineering regression and cannot calibrate production readiness without external validation. Preserve flags for manual review. Re-encoding, isolated-source masking and performance intent remain limitations.
