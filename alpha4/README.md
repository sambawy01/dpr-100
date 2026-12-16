# DPR-100 v3 Alpha 4

[Results](results/README.md) · [Matched comparison](results/comparison.csv) · [Per track](results/tracks.csv) · [Neutrality](results/neutrality.csv) · [Defects](results/defects.csv)

The test population is the fixed-clock, 4/4, vocal, stereo development suite. No grade thresholds, human time estimates, native stem scores or generalization to new prompts are supported. The same tracks informed earlier development.

## Baseline and chain of evidence

The annotated tag `v3-alpha3-baseline` points at 568ae8f53bdcc28cf026b4ddf977d38dd00a033d. The [lock file](baseline.sha256) covers Alpha 1–3 code and output, inventory, legacy module and prompts. The report requires all digests, reconciles every Alpha 3 Core score and checks the full 9 × 6 × 3 panel. The Alpha 4 protocol commit is 33bca53. The old tables stay frozen.

The new code decodes each verified original twice. The spectral path uses 44.1 kHz stereo, a 4096-sample periodic Hann window, 1024-sample hop and mean channel magnitudes. The transcription path uses a mono downmix at 11025 Hz resampled to 16 kHz, keeping the Alpha 3 bandwidth and Whisper settings. Neither path reads source masks. Separation utilities supply only constants and checksum verification.

## Source audit and scoring contract

The [Core equations](../alpha2/score.py), [operation price and repair rules](../alpha3/core.py) stay fixed. Alpha 4 uses these input changes.

| Measurement | Alpha 3 evidence | Alpha 4 evidence |
|---|---|---|
| Timing 20 and structure 15 | Accompaniment pulse support affects confidence, structure and warp eligibility | Direct magnitude flux checks the frozen beat and downbeat timeline. No change to the grid estimator. |
| Harmony 15 | Accompaniment partial curvature | Same estimator on all audible partials, including voices |
| Performance 10 | Two five-point continuity estimates | One whole-mix continuity estimate at full weight. The legacy function receives the same measurement in both half slots. A bed can hide a vocal gap. |
| Signal 15, mix 12, editing 13 | Original stereo measurements | Reused without changes. Translation and side trials used stereo and mid band powers computed before masks. |
| DPR-C key, chords and tuning | Accompaniment chroma | Direct channel magnitude peaks with the same templates |
| DPR-C lyrics and ordered cues | Enhanced vocal transcription | Unmasked transcription with no supplied text |
| DPR-C vocal activity and boundaries | Separated vocal occupancy and first/last activity | Omitted on both sides of the matched comparison |
| Other controls | Full-mix tags, time, level and meter | Same inputs and formulas |

All inherited measurements and repair trials are joined by verified audio identity. Alpha 4 retains the earlier full-length timeline, level metrics, waveform trials, crossfade trials, excerpt-based Rubber Band stress tests and original mix tags. The waveform, warp and stereo costs remain provisional. No inference that the service supplied multitracks is permitted. The vocal tag and style tags remain uncertain proxies.

[Control weights](../alpha3/README.md) change only for arrangement (11 instead of 15) and vocal specification (3 instead of 5). Columns report raw contributions out of 94. The total is 100 × sum / 94. The two-step audit first rescales the same 94 points from Alpha 3 (`matched3`), then changes the inputs to direct audio (`c4`). The first change measures coverage, the second measures sensitivity to preprocessing. Neither establishes which estimate is correct. The comparison includes changed key estimates and clock support flags, plus mean changes in affected Core pillars. Missing evidence stops scoring. Score ranges use paired bootstrap differences, 10,000 draws with seed 31001, resampling briefs together and takes within model and brief. Intervals are exploratory, without multiplicity adjustment. Ranks tie at two decimals.

## Validation lab

[Fixture generator and thresholds](lab.py). Six sweeps include a clean reference and five controlled doses each. Grid jitter is injected directly into known beat times. Other sweeps use stereo samples. The pitch input is sinusoidal modulation, which can be intentional vibrato. The measured curvature is a response proxy. Phase cancellation includes a 3.01 dB allowance. Gap prevalence counts supported spectral frames. The [response table](results/response.csv) gives Spearman ordering and the first tested dose above baseline by more than 1e−6 measurement units. This is a sensitivity screen. It cannot estimate population error rates.

The nine aesthetic comparisons use identical clean 48-second 120 BPM beat annotations across three nominal roots. The generator changes one production choice at a time relative to the same repeated static pattern. Each pair passes the screening margin when the absolute net Core shift is at most two points. Report all pillar shifts as opposing effects can cancel. The largest column names the largest absolute pillar change. In these fixtures arrangement means structural integrity. Changes to backing timbre, level and space can have real effects on translation and editability. A flag needs investigation. These are deterministic regression probes with shared material, without a statistical equivalence claim. They bypass beat detection and do not validate lyrics or genre classifiers. Aesthetic invariance applies to technical suitability. Requested musical changes should affect adherence where explicitly required.

## Reproduce from the repository root

Start with the [Alpha 3 prerequisites and caches](../alpha3/README.md) including original mixes, ASR weights, tags3 and repair3. Use an empty words4 directory for a fresh run. Keep transcripts and audio outside the checkout. The report and lab write into the output directory given on the command line.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c alpha4/baseline.sha256
python -m alpha4.extract ..
python -m alpha4.asr ../release/mixes ../models/asr ../words4 3
python -m alpha4.lab ../report4
python -m alpha4.stress ../report4
python -m alpha4.report .. ../report4
python -m alpha4.audit ../report4
python -m unittest discover -s tests -v
```

The tests check the committed results. The audit reports single-component omissions, retrieval with single controls and total scores, and the six severity curves. A correct retrieval requires a strict win over all five other briefs. A tie for best receives no win. This diagnostic does not isolate a control intervention.

### Supplemental stress tests

After the initial nine cases we added two exploratory probes in [stress.py](stress.py). None of their outcomes informed scoring. The first adds a synthesized lead at three center frequencies over an unchanged backing, adjusting only the depth of a periodic 5 Hz pitch excursion. Compare each variant to its own unmodulated control at the same center. Use the same two-point tolerance. The second creates seven 50 ms gaps in a 440 Hz lead while increasing the relative level of a continuous 660 Hz bed. The number of frames above 9 dB is a candidate count, which may differ from the number of events. Neither example estimates incidence on natural songs. See [vibrato](results/vibrato.csv) and [masking](results/masking.csv).
