# DPR-100 Beta 5 proposal · Measure production work inside the DAW

**Decision requested at the end of the pilot** — Does the candidate predict which edits need corrective work, on unfamiliar music and in a second DAW, with less analysis time at comparable accuracy? Keep the Beta 4 scores, published weights, original listening protocol and Expansion 01 collection design frozen during development. This document proposes new experiments. It does not record a release or a preregistration.

## 1. Build one complete workflow first

Start with a producer dragging a full track into an empty project, establishing bar one, looping eight bars and exporting a usable edit. The operator needs to know whether the loop starts in the right place, holds time, closes cleanly and survives reopening. Use the same workflow for a stereo file in any host. For a verified multitrack delivery add a separate task to lower the bass 3 dB for eight bars, restore it and confirm the other pre-master signals were preserved.

Use the existing TEMPU validator and MIDI bridge for fixtures. Extend the DAWproject writer and a small offline test runner before committing to a new desktop engine. The inspected Voxa checkout only exposed the writer and web handoff. Confirm the desktop host's import, render, instrumentation and plug-in capabilities before choosing a native adapter. A neutral session file plus a rendered return and event log also permit a pilot in an existing DAW.

**First acceptance test** — The operator imports a labeled calibration session, saves, reopens and exports. An independent reader verifies media hashes, sample rate, onset offsets, tempo and meter changes, routing, fades, automation, plug-in delay compensation, tail length and channel order. Flag any unsupported feature. Use a dry identity test for linear routing and a tolerance established from repeated reference renders for nondeterministic processing. Compare identical pre-master taps, including shared returns. Keep nonlinear master processing out of the null test. Run the same exercise in a second DAW. Host failures belong to the adapter until isolated.

## 2. Protect independence and distinguish outcomes

| Output | Evidence and decision |
|---|---|
| DPR Core | Original delivered stereo, identical pipeline for all systems. Keep the seven frozen budgets and geometric aggregation for comparison. Expose evidence coverage and inherited values. |
| DPR-C | Prompt compliance, with the brief visible only during the separate adherence evaluation. |
| Native delivery | Provider or trusted generation receipt tied to job, file hashes and roles, then actual import, routing, leakage and edit tests. Distinguish unavailable, unverified, separated and verified native. |
| Producer effort | Fraction usable with zero repair, fraction finished within 300 active seconds, capped repair seconds, unfinished indicator and corroborated audible defects. |
| Forge assistance | Verified task success, time saved and unintended edits on a randomized assisted versus manual comparison. Keep product effects separate from the source model. |

Maintain three independent records. A sealed answer key holds intended events, injected faults and verified source provenance. A sanitized test item contains only what an ordinary producer receives for that task. A result record holds predictions, uncertainty, render hashes, corrective actions and adjudication. Freeze predictions and human ratings before joining to labels. The source session can establish the intended edit and exact sample position. Only the listening test establishes whether a change matters to a producer.

## 3. Use the seven pillars to drive real operations

| Beta 4 pillar | DAW challenge | Primary observable |
|---|---|---|
| Timing · 20 | Locate the first usable downbeat and repeat eight bars early, midway and late | First-beat and bar error, cumulative drift, manual grid corrections and coverage |
| Harmony · 15 | Compare labeled pitch trajectories with low bass, expressive glides and vibrato | Supported pitch range, cents error, false correction rate and abstentions |
| Structure · 15 | Move or join compatible sections with pickups, breakdowns and intentional repeats | Bar alignment, truncated transitions and corrective work |
| Signal · 15 | Import PCM16, PCM24 and float, then bounce with gain held fixed | True peak, integrated loudness, channel integrity and clipping against independent reference vectors |
| Mix · 12 | Fold to mono, then audition isolated and combined buses where available | Cancellation, localized loss of musical elements and consequences of a controlled fader move |
| Performance · 10 | Distinguish dropouts from rests, gates, sidechain pumping and tremolo | Channel-aware event recall, false flags per clean minute, duration error and audible severity |
| Editing · 13 | Loop, splice, change tempo by +5% and transpose +2 semitones in independent copies | Pass without intervention, new artifacts and time to repair the edit |

A failure can have multiple diagnostic tags. Assign one primary cause per repair so a timing slip at a join does not incur three penalties. Run clean controls through the identical warp or pitch engine. If multiple hosts disagree, investigate the host interaction before attributing the problem to a generator. Give no extra Core credit for access to MIDI, synthetic labels or separated stems.

## 4. Prioritize the failures already observed

1. **Opening alignment.** In [grid.csv](results/grid.csv), all 13 clean renders begin on a known beat and miss it within ±70 ms. The 10 with bar estimates begin their predictions one bar late. Test left context padding with exact time remapping, independent onset evidence and a confidence-based first-beat proposal. Include pickups, leading silence, count-ins, beatless intros and partial bars. Never insert a beat at zero unconditionally. Report first usable bar error separately from full-track F1.
2. **Broken beats.** Compare pulse confidence, phase, bar rotation and meter independently. Preserve a useful pulse when bar identity is unresolved. Test offbeat bass placement and kick density independently. A stable pulse with uncertain bar one should offer a manual anchor and record the correction.
3. **Continuity.** Preserve a native-rate digital check before resampling and a second path for attenuated, dithered and codec-affected interruptions. Evaluate the 12 kHz baseline and original-rate candidate on identical edits, then isolate the effects of sample rate, channel merging and recurrence suppression. Include repeated real failures and intentional one-off mutes. Uncertain intent goes to review.
4. **Pitch and signal.** Add low-frequency tests with multiple harmonics, isolated tones, chords and live instruments. Compare longer windows with the existing detector. Keep unavailable evidence explicit. Validate full-resolution true peak and BS.1770 loudness separately from the Voxa quick badge. Remove stem-count assumptions from any claimed native classification.

The 13 related controls cover 9.35 minutes. Zero candidate flags on these controls yields an illustrative one-sided 95% upper bound of 0.32 flags/min under a homogeneous Poisson model, −ln(0.05)/minutes. Even 30 zero-event minutes would only just clear 0.1 under that assumption. Use at least 60 fresh clean minutes across independent compositions, multiple rendering engines and real sessions for the next screen. Estimate uncertainty by composition and disclose sparse strata. Do not treat repeated edits as independent songs.

## 5. Spend compute where it improves an outcome

- Keep storage, model inference, allocations, locks and analysis off the real-time audio callback. Feed a bounded queue, drop or defer previews under load and keep the original audio intact for offline evaluation. Prioritize stable playback over live suggestions.
- Decode the full source once per compatible pipeline. Cache the original-rate evidence, lower-rate views, onset and power frames and neural outputs. Preserve the frozen decoder path until equivalence tests pass. Key artifacts by content, decoder, sample format, analysis settings, model digest, code revision and upstream hashes. A scoring-only change should require no decoding or inference.
- Track edited ranges and downstream buses. A gain change after the analysis tap should reuse upstream features. Expand invalidation for lookahead, latency and reverb tails. Recompute global tempo, integrated loudness and any stateful path without a verified restart point. Compare incremental and full runs on identical revisions.
- Start GPU development on the union of timing carryovers and missing bar estimates. [AI](../beta4/results/tracks.csv) has 13 + 40 − 5 = 48, [references](../beta4/results/references.csv) have 12 + 20 − 10 = 22. Add a seeded, stratified 20-item audit of the remaining 131 to detect confident failures. This 90-item development pass skips 111 of 201 neural jobs. Actual savings depend on duration and overhead. No population estimates from the selected subset.
- Preserve the [full GPU validation protocol](../beta4gpu/README.md) for the final comparison, including 201 complete files and 96 synthetic tests. Benchmark full inference against the routing policy before deployment. For official scoring, do not let model identity or available quota choose the detector. Separation remains diagnostic only.
- Profile cold and warm wall time per audio hour, GPU seconds, peak memory, cache hits and cost per verified task. At 48 kHz and 128 frames the callback period is 2.67 ms. A provisional target on a named reference machine is p99.9 callback time below 2 ms and no underruns in 30 minutes under a defined load. Record maximum callback time too. This period is not device round-trip latency.

## 6. Validate with producers, then expand

Use the [existing pilot](../beta4/session.md) unchanged first. Each producer works independently on 18 common songs plus three hidden repeats in three sittings. Keep the original 30-second pulse and bar marks, full-song audition and 300-second repair cap. Auto-warp, correction hints, normalization and scores stay hidden. Log active corrective time separately from audition, routine edits and render waits. Permit the producer to correct timer classifications. Store only task-scoped events with consent. Add opening alignment as a separate experiment after the original forms are locked.

Treat unfinished runs as right-censored for time-to-completion analysis. Publish restricted mean active repair time to 300 seconds and completion rates together. For the assistance trial, use fresh counterbalanced equivalent tasks, randomize manual versus assisted conditions across producer and song and hide the condition from the return-file adjudicator. Measure time saved only alongside unchanged or better success and protected-region integrity. The founder and Ali form a workflow pilot. Recruit independent raters across genres for external claims.

Compare Beta 4 and the candidate on held-out compositions for coverage, false interventions, timing accuracy and prediction of real producer effort. Split by composition and source session before creating variants. Freeze rules and the minimum useful improvement before unsealing the test set. Block promotion when a gain depends on lower coverage or an unsupported genre. Preserve disagreements and publish uncertainty for paired differences.

Use the 162 AI songs and 39 references for regression. Seven of eight adjacent Beta 4 model comparisons span zero in the existing paired bootstrap. The [locked expansion](../expansion/README.md) adds 18 briefs × 9 models × 3 takes = 486 planned AI deliveries. Keep that prospective cohort separate from development and report failures. If completed, it brings the AI inventory to 648. Use paired genre and brief resampling, version checks and uncertainty groups before asserting ordinal differences. New meters, free tempo and multilingual material need a separate panel.

## Delivery order

1. Offline import and return contract, independent verifier, opening loop test and profiler.
2. Native-rate continuity, timing and bass candidates, with paired controls, cold/warm measurements and no official score changes.
3. Manual producer pilot, cross-host replication and a separate assisted editing trial.
4. Locked holdout, complete CPU/GPU comparison and prospective cohort evaluation. Publish only supported changes. Defer new plug-in hosting, voice effects and automatic mastering until they address a measured production bottleneck.
