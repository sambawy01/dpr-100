# Beta 3 development results

[Protocol and limitations](../README.md) · [Model means](comparison.csv) · [Tracks](tracks.csv) · [Contrasts](contrasts.csv) · [References](references.csv) · [Pulse events](events.json)

All 162 AI mixes and 39 professional references were hash checked and decoded in full for two new trackers. The neural timeline and six unaffected pillar scores were reused. The provisional comparisons carry Beta 2 forward on abstention. Changes use unrounded model means. Equal-weighted reference win rates compare against both catalogs and are not acceptance probabilities.

| Model | Core rank | Beta 2 | Provisional Beta 3 | Change | High / moderate / abstain | Reference win rate |
|---|---|---:|---:|---:|---|---:|
|ElevenLabs Music 2.5|1 → 1|92.73|92.74|+0.02|13 / 4 / 1|90.41%|
|HeartMuLa 3B|2 → 2|91.35|91.29|−0.06|15 / 3 / 0|83.99%|
|Lyria 4|3 tied → 3|90.52|90.55|+0.02|16 / 2 / 0|74.29%|
|YuE2-3B|3 tied → 4|90.52|90.40|−0.12|12 / 3 / 3|72.99%|
|Lyria 3.5|5 → 5|87.98|88.54|+0.56|10 / 7 / 1|66.60%|
|ACE-Step 1.5 XL|6 → 6|87.48|87.92|+0.44|11 / 5 / 2|63.25%|
|MiniMax Music 3|8 → 7|85.57|87.57|+2.00|11 / 7 / 0|57.85%|
|Suno 6.1|7 → 8|86.71|87.07|+0.36|10 / 5 / 3|55.93%|
|DiffRhythm 2|9 → 9|68.47|68.70|+0.22|11 / 4 / 3|18.36%|

The mean moves from 86.81 to 87.20. Of 162 recordings, 109 have high pulse support, 40 moderate and 13 abstentions. On the nine brief/take slots accepted across all models, ACE ranks fourth, Lyria 3.5 fifth and YuE2 sixth. These conditional results describe a smaller selected panel. Reference means move from 87.34 to 87.30 for MacLeod and 73.37 to 76.49 for Buckley. Two of 21 and ten of 18 recordings respectively lack a new score.

## Ranking uncertainty

The paired exploratory 95% intervals for Lyria 4 minus YuE2 (+0.15, −2.83 to +3.35) and MiniMax minus Suno (+0.50, −3.93 to +4.46) span zero. ElevenLabs minus HeartMuLa is +1.45 (−0.60 to +4.50). Lyria 3.5 minus ACE is +0.62 (−2.87 to +4.24). These intervals condition on the fallback and cannot resolve missing evidence.

MiniMax indie rock take 2 moves from 56.48 to 88.28. Median neural spacing is 0.70 s, versus 0.36 s on both new trackers. Their match F1 is 0.990, and approximately 61% of matches have a third vote. This one moderate-support take accounts for 1.77 of the 2.00 mean gain. Retaining Beta 2 except for high support leaves Suno ahead 87.03 to 85.97.

## Lab findings

- [Audio](lab.csv) · [Summary](validation.csv) · [Events](lab_events.json). The 48 additional renders yield mean event F1 of 0.978 across all consensus paths versus 0.943 for Beat This!, 0.916 for multifeature and 0.979 for DP. Two cases abstain. The ensemble has no demonstrated advantage over every individual method.
- All 28 legacy loops yield zero consensus F1 against the annotated beat phase. The detectors follow the offbeat subdivision, including on 21 high-support trials. In a post hoc [phase check](phase.csv) midpoint F1 averages 0.981, but the bass test returns unknown for all 28. Midpoints are a diagnostic and cannot be substituted for the raw result. Two fixed examples formerly near 6.33 now receive 20 for grid regularity while retaining the wrong phase. Across the AI panel 37 have low-frequency support for the selected phase, four a competing accent and 121 insufficient evidence. Do not equate agreement with correct beat placement.
- [Displacement](steps.csv). Timing falls on all 18 scorable fixed versus 140 ms step pairs. Two pairs have one abstention. [Fault injection](stress.csv) covers 972 single-tracker corruptions. Of 743 before/after observations, median absolute timing change is 0.009 out of 20. There are 33 changes above two points and a maximum near 15.06. The other 229 trials abstain after corruption, including 78 already unscored.
- The 76 renders are controlled variations of a small number of motifs. Only six AI briefs and two professional catalogs were used. No blinded producer validation or GPU execution took place.
