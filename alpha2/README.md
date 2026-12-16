# DPR-100 Core · Alpha 2

**Scope.** This experiment asks how the nine systems' delivered mixes behave in a fixed-clock 4/4 production session. All six existing briefs explicitly request that clock. Other profiles such as free time, beatless ambience, spoken word and deliberately changing meter require different applicable tests. A standalone pad can have flawless structure while lacking evidence to compute the full profile.

Aesthetics are outside the rubric. No points for variation, triad count, diatonicity, particular tuning, pitch range, a prominent singer, chorus presence, track length, bandwidth, loudness, crest factor, or conformity to a house spectral curve. Target matching is reported separately. Abrupt edits, expression, and phase effects can still trigger the measurements. We measure technical costs under specific playback or editing conditions, not intent. No producer-calibrated thresholds or grade labels are available.

## Measurement rules

The source of truth is [score.py](score.py), frozen with the measurement code before model means were computed. Development had access to Alpha 1 ranks and example Alpha 2 raw features. This is an exploratory within-dataset comparison, not independent validation. The seven caps are unchanged. A lower-is-better error gets 1 / (1 + (max(error − floor, 0) / half)²) of its points. Floors reflect resolution or a small tolerance. Half-credit distances are provisional. No min-max scaling against the nine models.

| Domain | Points | Evidence | Residual risk |
|---|---:|---|---|
| Timing | 20 | Fit one circular pulse frequency to Beat This! events. Subtract a repeating four-beat offset pattern limited to ±45 ms. Score median and P90 grid error and P85 interval jitter. Check clock support separately with a whitened accompaniment flux spectrum, including half/double time. | Rhythm interpretation can be wrong. Circular errors intentionally ignore whole-beat shifts. The structure test checks those separately. |
| Harmony | 15 | Analyze the curvature of persistent accompaniment partials around their own local log-frequency trend. Interpolate spectral peaks and measure median, P90 and large-error fraction. No scale, chord, key or temperament target. | Inharmonic textures, extreme vibrato and separator leakage affect the evidence. This measures local pitch continuity, not composition quality. |
| Structure | 15 | Estimate stable phase steps between flanks of eight beats or three downbeats. Correct the estimated slope over long gaps only when both flanks agree. Reduce the step penalty if onset or downbeat support is weak. Also check exposed endpoint steps. | A deliberately displaced phrase may cost grid work. A bar-length omission can escape this test. No claim that all requested material was delivered. |
| Signal | 15 | Measured true-peak attenuation needed to clear 0 dBTP, DC offset and sparse isolated sample excursions with immediate recovery. | Overs are headroom risk. This cannot establish audible clipping or classify synthesis defects. A high score means few measured hazards. |
| Mix | 12 | Half-second, ten-band stereo versus mono fold-down comparison. Remove common level differences. Score changes of spectral shape and material band cancellation in active windows. | Penalties reflect mono translation risk even if wide spatial effects were intended. Mix balance and genre were not judged. |
| Performance | 10 | Estimate vocal and backing masks separately. During sustained spectral flanks, evaluate short internal energy holes only when the original spectral bins corroborate them. Each source contributes five points. | Estimates are not native stems. Intentional gating may resemble a hole. Weak vocal content or accompaniment leakage can give false evidence. No phonetics, singer identity or naturalness claims. |
| Editability | 13 | Greedy alternating-beat anchor demand and held-out residual, level-compatible 4/8/16-bar stereo crossfade cancellation and measured Rubber Band tempo and pitch stress. | Compatible joins are only a subset. A transform result reflects that algorithm and source together. No estimated producer minutes. |

### Input provenance

Original [162 deliveries](https://github.com/sambawy01/dpr-100/releases/tag/v2.3-162songs) are read end to end and matched to [the frozen inventory](../pilot/v23-162.json) by SHA-256. All songs, including five under 110 s, stay in the primary analysis. Model, genre, reported score and target fields do not enter the Core scoring function.

Fresh 44.1 kHz two-channel spectral analysis uses a 4096-point periodic Hann window, hop 1024 and the two [Deezer Spleeter](https://github.com/deezer/spleeter) networks converted to [int8 ONNX for sherpa-onnx](https://huggingface.co/csukuangfj/sherpa-onnx-spleeter-2stems-int8). Squared magnitude ratio masks are applied to stereo spectra, retaining bins below approximately 6 kHz for the source diagnostics. A separate native decode supports impulse, edge and join measurements. The source mask cache is never published.

Unchanged measurements are reused by SHA-256 from [Alpha 1](../alpha/README.md) — the full neural beat/downbeat timestamps, interpolated peak, DC, duration and four Rubber Band tests per track on excerpts centered at 20%, 50% and 80%. No prior points are reused. Alpha 1 remains intact. The analysis code checks durations and requires all 162 observations. Remove caches or use new folders if extractor code changes.

### Replay from the repository root

Use the Alpha 1 Python 3.12 environment, NumPy 2.3.5, SciPy 1.17.0, ONNX Runtime 1.23.2 and FFmpeg 7.1.5. Obtain the original mixes via [pilot.release](../pilot/README.md). The network files are hash pinned in separate.py.

```sh
export OPENBLAS_NUM_THREADS=1
mkdir -p ../models
repo=https://huggingface.co/csukuangfj/sherpa-onnx-spleeter-2stems-int8/resolve/f315b4e699f7eab644977c7e69988733d877f6ee
curl -fsSL "$repo/vocals.int8.onnx" -o ../models/vocals.onnx
curl -fsSL "$repo/accompaniment.int8.onnx" -o ../models/backing.onnx
python -m unittest discover -s tests -v
python -m alpha2.separate ../release/mixes ../models ../masks2 4
python -m alpha2.extract ../release/mixes ../masks2 ../a2run 2
python -m alpha2.report ../a2run ../report2
```

### Reading the report

[Ranking](results/ranking.csv) uses the means of 18 unrounded scores per model. [Intervals](results/contrasts.csv) are exploratory percentiles from 10,000 resamples of the same six briefs across models, with independent take resampling within each model and brief. First-place frequencies include ties. There is one brief per genre. Reported pairwise intervals are unadjusted, with no winner certification.

The clock flag marks insufficient independent spectral support, beat coverage below 75%, or regular 4/4 downbeat intervals below 50%. [Subsets](results/subsets.csv) keep equal brief weights after screening. A blank result means an entire brief lacks eligible takes. [Control diagnostics](results/controls.csv) report strict ±1.5% BPM matches, estimated exact key via a simple accompaniment pitch-class profile and duration error. The key detector is exploratory, differs from v2.3, and is not a complete DPR-C score. No evidence supports a causal separation of model and codec effects.
