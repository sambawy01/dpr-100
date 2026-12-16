# DPR-100 Beta 5.1 · Experimental grid and transport

[Scores and coverage](results/summary.csv) · [Individual evidence](results/tracks.csv) · [Adjacent intervals](results/adjacent.csv) · [Boundary controls](results/openings.csv) · [Participant instructions](session.md)

The comparator is local tag v3-beta5.0-baseline at 94d2a03 with Voxa companion dpr-beta5.0-baseline at c632783. The candidate grid rules were committed at 120ba8f before the successful replay. These are development data. The producer worksheets are blank. No production deployment or public score replacement.

## Evidence

Full-source SHA-256 verification, decode, Voxa archive return and JUCE dry rendering passed on all 201. The decoded PCM hashes match the frozen pass. There were 437 AI and 84 reference two-cycle loop checks. Coverage rose from 120 to 146 AI tracks and from 19 to 28 references. All previously eligible items retained a loop. No score is awarded for choosing more loops.

- Retain previous anchors. Where missing, compare consensus, two half-time phases, supported intervening beats, their double-time union, and individual streams. Test rotations of 3/4 and 4/4. Require temporal spread, neural downbeat F1, multi-stream support and a margin over competing bar interpretations. The neural downbeat and pulse sources are correlated. Additional proposals require independent review.
- Of 20 references without anchors, four used the old pulse, four the neural stream and one the multifeature stream. Eleven remain unresolved. One neural substitution moved Core by +9.11, more than the total net reference change. Excluding it reverses the direction of the mean change. Treat the new reference mean as unstable.
- At a plausible missing first bar require an onset at the file boundary and support in the next bar. Five AI items and no references gained a time-zero proposal. Ten of 13 synthetic originals recovered their first bar. The other three abstained. Twenty-six shifted silence and pickup probes yielded zero false insertions. The lab shifts cached detections with the prefix and tests the boundary rule only. It cannot establish correctness on real intros.
- Use the median eight-bar span when at least one span per beat of an eight-bar phrase and 60% of possible spans pass and the 10–90 percentile spread is below 3% of the median beat interval. Otherwise use the single-interval median. The export uses the whole track. Separately evaluate on the first frozen eligible loop with tempo estimated only from subsequent timestamps. In the summary, one additional AI case is supported by the short fallback. On the identical 138 cases from Beta 5.0, 84 short, 107 adaptive and 115 long estimates fall within 70 ms. Prefer long as the comparison standard pending independent labels. This is within-grid consistency, not tempo ground truth.
- Recompute the existing clock and timing pillar from observed timestamps only. The project tempo, loop count and chooser confidence do not enter Core. Reconcile every original Core and all available old timing scores before substitution. Keep the prior 13 AI and 12 reference carryovers. Six other pillars and DPR-C remain frozen. Seven adjacent model intervals span zero in 10,000 paired brief/take resamples, conditional on carryovers. Only Suno above DiffRhythm excludes zero. The two Lyria 4 and YuE2 estimates differ by under 0.09. Preserve Beta 5.0 as the published comparator.

## Private pilot

Each listener has 18 balanced AI files, three reference controls and three hidden repeats. The diagnostic selection uses the Beta 4 balanced selector and samples two previously unresolved and one anchored reference. No inference of model superiority from this sample. Independently randomized codes and order. All recordings converted to stereo 44.1 kHz PCM24 FLAC with common factor 0.5 for headroom. Original tags are omitted. The two archives were CRC-tested and audio quantization verified. Recognition is possible. Keep the key outside both packages. No media or participant results enter git.

After both sheets lock, use ratings.py. Exclude repeats from the primary analysis. Report repeat consistency, matching of clear consecutive marks within 70 ms, recognition sensitivity, rater agreement and unresolved counts separately. Treat unfinished repairs as right-censored at 300 seconds. The founder is an informed participant. Obtain independent external ratings before generalizing.

## Replay

Use the Beta 5.0 environment, frozen Beta 3 raw flux under ../b3raw, groundtruth outputs and a separate private directory. The run always uses the offline host. Panel creation generates new private codes and a new selection, so retain the original key for returned forms.

```sh
sha256sum -c beta51/baseline.sha256
sha256sum -c beta5/inputs.sha256
python -m unittest beta51.test_grid
python -m beta51.run .. ../forge5 ../new51
python -m beta51.report .. ../new51 ../summary51
python -m beta51.lab ../gt2 ../summary51/openings.csv
python -m beta51.panel .. ../new-private
python -m beta51.ratings ../new-private/PRIVATE.csv ../Ali-complete.csv ../Producer-complete.csv ../decoded-private.csv
```
