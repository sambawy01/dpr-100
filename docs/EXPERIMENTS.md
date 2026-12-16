# DPR-100 research history

[Desktop start](../DESKTOP.md) · [All 110 automated tests](TESTS.md) · [129 evidence files](EVIDENCE.md) · [Voxa integration tests](https://github.com/sambawy01/Voxa/blob/feat/dpr-beta5/tests/test_forge_audit.py)

**Status at handoff.** Beta 5.0 is the comparator. Beta 5.1 is a development candidate. Beta 5.2 has recovery simulations and a runnable GPU job. The absence of a verified GPU archive or independently locked ratings precludes claims of either result. The 162 AI recordings represent nine systems, six briefs and three takes. Variants of a recording are paired observations. They do not increase the number of independent briefs.

## What was measured and what changed

| Stage and protocol | Test design and interpretation | Evidence |
|---|---|---|
| [Legacy](../TEST_REPORT.md) | The historical 72-song report covers four systems, six genres, dual key conditions, five engineering pillars and Welch comparisons. The 108-card snapshot is retained for hash replay. Do not use its root leaderboard as the v3 ranking. | [162-song release](https://github.com/sambawy01/dpr-100/releases/tag/v2.3-162songs) · [updated v2 source](https://github.com/sambawy01/dpr-100/tree/7fb1f48) |
| [Pilot](../pilot/) | Add 54 slots. Detect duplicates, failed decoding, short media, inventory errors and timing after a silent break. Keep whole-track hashes. | [Manifest](../pilot/v23-162.json) |
| [Alpha 1](../alpha/) | Introduce seven budgets, full-song timing, tuning and form. Resample paired briefs, omit pillars and briefs and compare subsets to diagnose rank dependence. | [Run](../alpha/results/) |
| [Alpha 2](../alpha2/) | Protect intentional repetition, static harmony and gaps. Compare separated evidence and brief controls. Test mono translation, ceiling effects and sensitivity to replacing only structure. | [Run](../alpha2/results/) |
| [Alpha 3](../alpha3/) | Measure gain, DC, edge and stereo repairs, calibrate operation cost and score ten prompt controls. Cross each source against alternate briefs. Burden remains an engineering proxy. | [Calibration and DPR-C](../alpha3/results/) |
| [Alpha 4](../alpha4/) | Match direct and masked analyses on common budgets. Inject graded defects, test retrieval, compare clean musical variants and expose vibrato bias. Source extraction establishes no native provenance. | [Masking, response and neutrality](../alpha4/results/) |
| [Alpha 5](../alpha5/) | Compare pitch trajectories under modulation and jitter. Test short holes, overlays and channel reversal. Inspect remaining ceiling and unmeasurable cases. | [Challenges](../alpha5/results/) |
| [Alpha 6](../alpha6/) | Compare aggregation, attenuation depth, timing localization, interleaved pulses and omitted pillars. The initial candidate had seven neutrality failures and three abstentions. Retain it for regression. | [Rejected trial](https://github.com/sambawy01/dpr-100/tree/bef5fb2/alpha6/results) · [Revised trial](../alpha6/results/) |
| [Alpha 7](../alpha7/) | Vary AM depth, pitch drift, codec, recurrence, unilateral cuts and smooth envelopes. Initial replay penalized deep tremolo. Retest smooth fades alongside true repeated damage. | [First replay](https://github.com/sambawy01/dpr-100/tree/2bcae3e/alpha7/results) · [Final](../alpha7/results/) |
| [Beta 1](../beta1/) | Compare 39 references across two catalogs with artist weighting. Exercise anonymization, packet integrity, bootstrap and simulated reliability. Catalog comparisons cannot substitute for human repair data. | [Reference panel](../beta1/results/) |
| [Beta 2](../beta2/) | Compare fixed and local grids using ramps, steps, gaps, groove and perturbations. Investigate missed ramps and split gaps before replaying all 201 recordings. | [First trial](https://github.com/sambawy01/dpr-100/tree/67b3629/beta2/results) · [Replay](../beta2/results/) |
| [Beta 3](../beta3/) | Fuse neural, multifeature and dynamic-programming streams. Check refractory matching, missing votes, abstention and phase locking. Agreement can still preserve a shared offbeat mistake. | [Early failure](https://github.com/sambawy01/dpr-100/tree/6187424/beta3/results) · [Stress tests](../beta3/results/) |
| [Beta 4](../beta4/) | Test half-beat shifts, missing pulses, 3/4 and 4/4 rotations and stable accent vetoes. Prepare paired producer sessions. | [Full panel](../beta4/results/) |
| [Beta 4 GPU](../beta4gpu/) | Exercise transport, filter bank and disagreement guard. The first Drive check found an empty checkpoint folder. Neither successful CUDA inference nor the cause of the interruption was established. | [Offline tests](../tests/test_beta4gpu.py) |
| [TEMPU and Forge](../groundtruth/TEMPU-AUDIT.md) | Probe plan validation, MIDI edit invariance, note fidelity, playback versus intent, XML escaping, peak undersampling and the 11.5-point badge flag. The fast web badge is separate from Core. | [Forge observations](../groundtruth/results/forge.json) · [External source](https://github.com/ethanplusai/tempu/tree/30b81185da39c87d1b498473236b59e3468a1276) |
| [Ground truth](../groundtruth/) | Compare 13 related arrangements, 78 dry buses and 5,392 MIDI events. Test 140 ms splices, broken beats, vibrato, tremolo, phase inversion and 52 initial cuts. On 117 randomized cuts, baseline localized 111 and the experimental exact-zero rule localized 117. Test repeated intentional rests independently. | [Raw trials](../groundtruth/results/) |
| [Beta 5.0](../beta5/) | Reopen Forge projects, check routing and hashes, render through JUCE, compare 416 loop bounces, change bass gain and verify restoration. Test fixed short and long span tempi against earlier loop lengths. | [201 returns](../beta5/results/) |
| [Beta 5.1](../beta51/) | Evaluate tempo selection, first-bar recovery, competing meter and pulse hypotheses, professional coverage and blinded packet generation. Coverage rose from 139 to 174. Long spans beat the selector on matched observations. Seven of eight neighboring score intervals span zero. | [Results](../beta51/results/) · [Blank protocol](../beta51/session.md) |
| [Beta 5.2](../beta52/) | Simulate interrupted workers, missing CUDA, corrupt checkpoints and a 299-row archive. The full target is 201 recordings and 96 probes plus GPU and completion records. Live CUDA validation awaits verified output. | [Notebook](../notebooks/DPR-100-Beta5.2-GPU.ipynb) |
| [Expansion 01](../expansion/) | Check 18 new briefs, balance, unique seeds, resume and failure records. The 486 planned slots are separate from the observed cohort. | [Collection queue](../expansion/queue.csv) |

## Historical scratch experiments

These [preserved scripts](archive/) are research snapshots. Use an isolated copy of the matching revision and examine relative paths before replay. Some require old caches and can overwrite derived results. The versioned modules above are the supported reproductions.

| Script | Purpose |
|---|---|
| [audit](archive/audit.py) | Check legacy totals, brief targets, corrected contrasts and pillar means. |
| [clock_test](archive/clock_test.py) and [reeval](archive/reeval.py) | Simulate kicks with an eight-bar break. Compare return delays with residual and coverage diagnostics. |
| [prototype5](archive/prototype5.py) and [check5](archive/check5.py) | Prototype stereo partial tracking and short-hole detection. Probe modulation depth by carrier and rate. |
| [probes7](archive/probes7.py) | Inspect gate, loop, tremolo and progression events at three roots. |
| [checkbeats](archive/checkbeats.py) | Look for missing or sparse reference downbeats in cached neural output. |
| [summary2](archive/summary2.py) | Inspect local-clock decisions and differences by reference artist. |
| [preflight3](archive/preflight3.py) and [r3](archive/r3.py) | Stage tracker stress tests and compare confidence, consensus pairs and provisional scores. |
| [nbsmoke](archive/nbsmoke.py) | Exercise a subset of Beta 3 notebook cells using CPU substitutions. |
| [recheck](archive/recheck.py) | Investigate jitter and rebuild Beta 3 lab events. Writes into the results tree. |
| [check4](archive/check4.py) | Compare low-frequency energy rises at consensus beats and intervening midpoints. |

## Replication and privacy

The desktop handoff reran 88 standard tests, 22 additional lab, DAW, grid and notebook tests, and three companion Forge archive tests. The earlier TEMPU audit also passed 58 upstream JS tests and 110 native tone cases. Those third-party checks are separate from the 110 DPR methods. Counts describe test executions, not independent samples or a producer endorsement.

Use the evidence inventory for exact counts and fields per table. The Git history preserves superseded candidates. Retain raw run archives privately with runtime, model versions, hashes, accepted and failed items and the exact source revision. Never publish recordings, real listening forms, participant mappings, local OAuth state or Drive IDs in this public tree.
