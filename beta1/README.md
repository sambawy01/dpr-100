# DPR-100 v3 Beta 1 pilot

[Locked protocol](protocol.md) · [Catalog and source hashes](catalog.json) · [Results](results/README.md) · [Blind instructions](instructions.md)

## Endpoints

1. Core remains the Alpha 7 seven-pillar geometric score out of 100. The primary ranking is a mean of 18 song scores per model. Freeze tag v3-alpha7-baseline points to ed1d81402c851ff67ddcaa30bfe78d2d1b60924c. All 162 original files were hash checked and decoded in full. Pitch and continuity were rerun. The other five unchanged pillar scores were carried forward, and the control contributions were summed independently. The report requires byte identity for all five replay outputs. No prompt scores, estimated stems or repairs contribute to Core.
2. The empirical calibration maps each Core score x to a percentile against two fixed professional production music catalogs. For each artist a compute p(a,x) = 100 × mean over their songs y of [I(x > y) + 0.5 I(x = y)]. Average the two artist percentages equally, then average across deliveries. Higher means more of this panel scored below the delivery on this editing task. Transform before averaging so the relative ranking can change. A value of 50 denotes parity in pairwise comparisons. No claim of 50% professional acceptance follows. Per-pillar comparisons are diagnostic and use their own distributions.
3. Human criterion validity is pending. Blinding covers names, metadata, scores and assignments. Audio can reveal identity or suggest prior exposure. The study records recognition and cannot guarantee perceptual blinding. Producer results remain independent of both scoring endpoints.

## Reference population

The 21 tracks by [Kevin MacLeod](https://incompetech.com/music/royalty-free/) and 18 by [Scott Buckley](https://www.scottbuckley.com.au/library/) were sourced directly from the composers' catalogs. See the manifest for exact titles, attribution, URLs, native rates and hashes. Source audio stays outside version control. Catalog availability and the initial selection of titles make this a convenience sample. Neither composer was asked to participate or endorse this study. These are released stereo masters with no claims about their session files or repair needs. The distribution is dominated by instrumental library and cinematic music, unlike the six 4/4 vocal briefs. Free tempo, rubato, sparse arrangements and processing choices may all change a fixed-clock score. There is no population-wide professional pass mark.

Reference measurements use the pinned Beat This! models and native safety, join and transformation checks from the earlier benchmark, direct stereo clock and mono translation measures at 44.1 kHz, and direct pitch and interruption analysis at 12 kHz. As in Alpha 7, full recordings inform the measurements, with the transform stress test using three four-second excerpts. The relative intervals jointly resample six briefs, three takes within each selected brief per model, and titles within each fixed artist. Reference draws are shared across models. Results are 2.5 and 97.5 percentiles of 10,000 draws, seed 31001, without multiplicity correction. First-place frequency includes ties. Two-decimal model means determine ranks. Only two catalogs and six independent briefs limit generalization.

## Replay

Use the [Alpha environment and pinned ONNX downloads](../alpha/README.md) and the original release. Start in this checkout with models and release/mixes in the parent folder. Allow space for the private WAV files, stereo replay and caches.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p ../b1
sha256sum -c beta1/baseline.sha256
python -m alpha7.decode ..
python -m alpha7.report .. ../fresh7
python -m beta1.references .. ../b1/references.csv
python -m beta1.report ../fresh7 ../b1
python -m unittest discover -s tests -v
```

## Private study workflow

```sh
python -m beta1.blind .. ../panel-b1
python -m beta1.audit ../panel-b1
python -m beta1.validate ../panel-b1
```

The first command generates a new randomized panel and refuses to overwrite an existing one. Keep PRIVATE.csv with the coordinator and preserve the original assignment. For independent producers randomly assigned to P01 through P09, provision only their own folders as standalone copies. Files use hard links in coordinator storage and should stay read-only. Full stereo files are standardized to 44.1 kHz float WAV to remove identifying file formats. No loudness processing is baked in. Session forms identify tracks only by random codes. The audit checks headers, lengths, assignment coverage and repeats. No packets have been sent.

Screen and consent qualified raters, record credentials separately, and collect the completed ratings.csv files into the matching folders. Preserve signed-off copies before analysis. Run validate again after data lock. The tool checks assignment and range constraints. Eligibility, independence and the integrity of self-reported times require human oversight. Analyze medians by track and agreement using interval alpha with squared distances on 1–5 (equal ratings count per item). Treat repair time as capped and report the number unfinished. Interpreting the scale as equally spaced is an assumption. The association is descriptive. This pilot cannot substitute for prospective validation across new briefs, independent producers and style-matched references.
