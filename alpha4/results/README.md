# Alpha 4 • stereo audit of the 162-track panel

**Research status — fails the extended aesthetic screen.** Retain the locked Alpha 3 baseline. The new scores show sensitivity to the measurement pipeline. Do not interpret lower scores as new defects in unchanged recordings. No native multitrack delivery was evaluated.

[Method and reproduction](../README.md) · [Comparison](comparison.csv) · [Paired differences](contrasts.csv) · [Tracks](tracks.csv) · [Evidence](evidence.json)

## Aesthetic tests

All 27 initial [paired comparisons](neutrality.csv) were inside the ±2 point screening margin. Replacing a static chord with a progression changed the score by +0.58 to +0.63. The largest absolute shift was 1.54 for a denser arrangement. These clean generated examples hold the beat annotations fixed.

All six additional [vibrato comparisons](vibrato.csv) fell outside the same margin. A 5 Hz intentional modulation of ±20 cents lost 3.53–4.28 points. At ±40 cents the loss reached 7.01–8.25. Local pitch curvature penalizes intentional expression. This establishes a failure mode. It does not establish how often the failure occurs in any particular model. The provisional seven-pillar method was left intact to expose the effect.

## Defect tests

[Six response curves](response.csv) · [All 36 doses including controls](defects.csv) · [Lead masking](masking.csv)

The lab counted every single-sample impulse and measured DC within 0.000001 linear units. As jitter and modulation increased the respective readings rose. The phase metric has a dead zone. The gap metric remained at zero for the 10 and 20 ms cases. With seven identical 50 ms lead interruptions, increasing a continuous backing tone from silence to equal amplitude drove the fraction of supported frames crossing 6 dB from 2.89% to zero. Whole-mix continuity has limited sensitivity to defects confined to a single part.

## Reading the rankings

The no-harmony column removes 15 points and rescales the remaining 85. It is a diagnostic. In particular, ACE-Step moves from third to fifth when this one pillar is omitted. HeartMuLa loses 4.02 harmony points when switching inputs, offset by a 0.20 continuity gain. The 0.13 point Core advantage for ACE-Step over HeartMuLa is smaller than this measurement sensitivity.

C3 matched drops the six vocal activity points and rescales the remaining 94. Compare that column with C4 to isolate the effect of changing to the original mix. See the [single-component omissions](omissions.csv), [cross-brief scores](cross_brief.csv) and [retrieval checks](retrieval.csv). Only six distinct briefs were tested. No held-out confirmation or human calibration was performed.

|Model|Core A3|Core A4|A4 without harmony|C3|C3 matched|C4|
|---|---:|---:|---:|---:|---:|---:|
|elevenlabs_v25|1 (90.79)|1 (88.35)|1 (93.92)|1 (72.34)|1 (73.23)|1 (74.22)|
|lyria_4|3 (89.11)|2 (87.09)|2 (92.30)|3 (69.35)|3 (69.50)|3 (70.65)|
|ace_xl|6 (87.52)|3 (86.24)|5 (88.51)|2 (71.29)|2 (71.56)|2 (71.98)|
|heartmula_3b|2 (89.93)|4 (86.11)|3 (91.65)|9 (43.30)|9 (41.77)|9 (43.08)|
|lyria_35|4 (87.81)|5 (85.99)|4 (91.64)|6 (55.11)|7 (53.21)|7 (53.36)|
|yue2_3b|5 (87.71)|6 (85.35)|6 (88.45)|5 (57.37)|5 (57.29)|5 (58.94)|
|suno_61|7 (85.20)|7 (84.37)|7 (86.89)|4 (64.26)|4 (65.27)|4 (67.20)|
|minimax_music3|8 (83.65)|8 (80.54)|8 (85.40)|8 (51.35)|8 (49.95)|8 (52.39)|
|diffrhythm_2|9 (77.17)|9 (75.53)|9 (76.09)|7 (53.87)|6 (53.87)|6 (54.23)|
Cells give rank (mean points). Only the harmony and continuity pillars moved in Core. The pulse confidence flag never flipped. On DPR-C the key estimate changed on 21 deliveries. The Lyria 3.5 and DiffRhythm exchange of positions already appears under matched coverage. Changing the input thereafter left every DPR-C rank unchanged. Full DPR-C identified 138 intended briefs, while lyrics alone identified 158. This retrieval problem still admits shortcuts.

For ElevenLabs minus Lyria 4 on Core the estimated gap is 1.27 [−2.60, 5.09]. For ElevenLabs minus ACE-Step on DPR-C it is 2.24 [−4.90, 9.55]. Neither first-place margin establishes superiority. The ACE-Step minus Lyria 3.5 DPR-C gap of 18.62 [12.55, 23.99] is more robust within these six briefs. Intervals are paired, 95% and exploratory.
