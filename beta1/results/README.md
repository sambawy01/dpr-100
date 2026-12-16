# Beta 1 results

[Protocol](../protocol.md) · [Methods](../README.md) · [Models](comparison.csv) · [Tracks](tracks.csv) · [Pairwise uncertainty](contrasts.csv) · [References](references.csv) · [Catalog means](catalog_summary.csv) · [Human study status](validation.json)

All 162 deliveries reproduce Alpha 7 Core and its ordering. The two-catalog percentile is a second endpoint. Each number below except Core and rank is a percentage of reference comparisons won, with half credit on ties. The combined column averages the two catalog columns before rounding.

| Core rank | Model | Core | Relative rank | Combined | MacLeod | Buckley |
|---:|---|---:|---:|---:|---:|---:|
|1|ElevenLabs Music 2.5|92.73|1|89.59|82.28|96.91|
|2|HeartMuLa 3B|91.18|2|83.47|74.34|92.59|
|3|Lyria 4|90.52|3|73.15|57.41|88.89|
|5|YuE2-3B|87.65|4|70.90|56.61|85.19|
|4|Lyria 3.5|87.98|5|66.58|47.35|85.80|
|6|ACE-Step 1.5 XL|87.06|6|63.40|44.71|82.10|
|7|Suno 6.1|86.29|7|57.30|36.51|78.09|
|8|MiniMax Music 3|83.57|8|54.01|33.33|74.69|
|9|DiffRhythm 2|68.47|9|22.77|6.35|39.20|

The two catalogs disagree on fourth place. YuE2 minus Lyria 3.5 is +4.32 percentage points with a paired exploratory 95% interval of −18.92 to +25.46. Lyria 3.5 minus ACE is +3.17 (−14.15 to +20.37). ElevenLabs leads HeartMuLa by 6.13 (−2.09 to +16.75). Six briefs constrain these comparisons.

## Scope check

The catalog mean gap is 13.97 Core points. Mean timing alone is 18.94/20 versus 10.46/20. As a post hoc diagnostic, omit timing on both sides and renormalize the six remaining geometric weights to total 100. The catalog mean gap falls to 0.86 points, and Suno rises from seventh to first in the relative comparison. Other pillars still use the inferred grid. This exercise cannot distinguish detector error, meter or tempo choices and actual repair needs. The fixed-clock task must be specified when presenting these results.

## Human evidence

All 540 blinded assignments passed the private package audit. Zero producer forms have been returned. No claim about producer agreement, preferred outputs, time saved or acceptance is supported yet. Keep the scoring protocol locked through independent data collection. Expand to style-matched, vocal, tempo-annotated releases from more engineers before interpreting these reference percentiles as professional norms.
