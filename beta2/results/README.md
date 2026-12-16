# Beta 2 development results

[Method](../README.md) · [Models and sensitivity](comparison.csv) · [Track decisions](tracks.csv) · [Pairwise intervals](contrasts.csv) · [Reference decisions](references.csv)

| Model | Beta 1 Core | Beta 2 Core | Rank before → after | Adjusted tracks | Reference win rate before → after |
|---|---:|---:|---|---:|---|
| ElevenLabs Music 2.5 |92.73|92.73|1 → 1|0|89.59% → 89.59%|
| HeartMuLa 3B |91.18|91.35|2 → 2|1|83.47% → 84.68%|
| Lyria 4 |90.52|90.52|3 → 3 tied|0|73.15% → 73.15%|
| YuE2-3B |87.65|90.52|5 → 3 tied|5|70.90% → 75.44%|
| Lyria 3.5 |87.98|87.98|4 → 5|0|66.58% → 66.58%|
| ACE-Step 1.5 XL |87.06|87.48|6 → 6|1|63.40% → 64.53%|
| Suno 6.1 |86.29|86.71|7 → 7|1|57.30% → 59.26%|
| MiniMax Music 3 |83.57|85.57|8 → 8|4|54.01% → 57.32%|
| DiffRhythm 2 |68.47|68.47|9 → 9|0|22.77% → 22.77%|

All original 162 deliveries and 39 references reproduced their previous timing scores within tolerance. Mean Core rose from 86.16 to 86.81. Of 162 tracks, 145 were classified as steady, five had insufficient support and 12 qualified. YuE2 changed on all three acoustic pop takes, one hip-hop/R&B take and one funk/neo-soul take. Halving the adjustment puts YuE2 fourth at 89.27. Lyria 4 leads YuE2 by 0.0054 before rounding, with an unadjusted paired 95% interval of −2.88 to +3.07. Lyria 3.5 leads ACE by 0.50 (−3.56 to +4.18).

On the secondary catalog comparison YuE2 moves from fourth to third and Lyria 4 from third to fourth. The reference catalogs are unchanged. Of 39 references, 24 were classified as steady, 12 had insufficient support and three triggered the discontinuity guard. The 13.97-point difference between composer means persists. Improved treatment of predictable variation does not resolve sparse beat detection or validate cross-genre fairness.

## Lab

- [330 synthetic sequences](synthetic.csv) cross five tempi, three lengths, eleven variants and two timing resolutions. 30/30 rubato and 22/30 ramps received credit. No other condition did, including all 30 ramps with superimposed phase steps. These are correlated interventions on known timelines.
- [28 rendered audio trials](audio.csv) use four roots and seven variants of the same motif. Playback rate and pitch vary together. Beat This! recovered sufficient evidence for credit on 3/4 rubato and 2/4 ramp examples. None of the 20 other examples gained credit. Two fixed examples yielded only 61 detected beats out of 96 expected and scored about 6.33/20. These are outstanding detector failures.
- In the [second trial](../trial/second_audio.csv), one 140 ms step on a ramp gained credit because the detector spread it over two long intervals. The final guard groups consecutive long intervals before measuring return phase. The revised lab uses this case for development. It is not an independent estimate of field accuracy.
- [162 paired timeline interventions](perturbed.csv) shift all detected beats after the midpoint by 140 ms. The clock is refit using a pulse train and every fourth detection as a downbeat. No altered timeline qualified for adaptive credit. Timing fell on 148 and rose on 14, with median change −2.93 of 20. A phase change can improve an already imperfect global fit. These interventions do not measure audio-level detection rates.

The test panel remains familiar. Producer forms are still pending. Keep the fixed comparator available and validate beat interpretation against manual tempo maps before promoting the adjustment.
