# VOXA DPR-100 Core • v3 Alpha 1

This is a research implementation for the six constant-tempo, 4/4 vocal briefs in v2.3-162songs. All seven Core domains contribute points. Scope is restricted to the delivered mix. No stem, controllability, generation reliability, human acceptance, or repair-time scores are inferred. The weights and thresholds are provisional, and the numerical scale has changed. Do not reuse v2 grade bands.

## Replay

Use the repository root, Python 3.12, FFmpeg 7.1.5 with the rubberband filter, and the dependencies in alpha/requirements.txt. Keep inputs and generated files outside the checkout. Obtain the ten release archives and metadata as described in pilot/README.md. The release inventory pins SHA-256 for every recording. The small0 model and logmel frontend are MIT-licensed ONNX conversions by nilsbc of [Beat This!](https://github.com/CPJKU/beat_this) by F. Foscarin, J. Schlüter and G. Widmer (ISMIR 2024). See the [model card and license](https://huggingface.co/nilsbc/beat-this-onnx). Model downloads are verified before inference.

```sh
python -m pip install -r alpha/requirements.txt
export OPENBLAS_NUM_THREADS=1
mkdir -p ../models
for name in beat_this_small0 logmel
do
  curl -fLsS "https://huggingface.co/nilsbc/beat-this-onnx/resolve/0d66b58ee1b3b42ec5e82334949626295f3ed82b/$name.onnx" -o "../models/$name.onnx"
done
python -m unittest discover -s tests -v
python -m pilot.release ../release
python -m alpha.beats ../release/mixes ../models ../cache3
python -m alpha.extract ../release/mixes ../cache3 ../raw3 2
python -m alpha.verify ../cache3 ../raw3
python -m alpha.report ../raw3 ../report3
```

Use fresh cache and measurement directories for each extractor revision. For parallel operation, alpha.batch can replace alpha.extract while alpha.beats is still filling its cache. That mode waits for every cache entry, so check inference logs for failures. Score changes alone only require the last command. Results include all unrounded per-track scores, per-model means, sample deviations, all 36 unadjusted exploratory paired bootstrap contrasts, leave-one-brief and leave-one-pillar analyses, and a JSON file of raw measurements with beat, downbeat and candidate transition times. The report requires all 162 records. No failure imputation or selection of preferred takes.

## Measurement contract

FFmpeg decodes original stereo to float32 at native rate. A separate mono decode at 22,050 Hz provides the 50 Hz neural timeline. Model calls overlap with exchanged context and discard edge predictions in interior windows. Music and manipulation features use a 12 kHz mono derivative. The scoring function in score.py is the normative specification. A component uses either a clipped linear ramp or q(e,t,h) = 2^(-(max(0,e-t)/h)^2). The latter halves at t+h. Inputs are engineering hypotheses and have not been fit to producer labels. The tolerances were set during development after seeing legacy results and a sample of raw features, before aggregating Alpha scores. This is a pilot, not a held-out validation set.

| Domain | Points | What earns credit | Important uncertainty |
|---|---:|---|---|
| Timing | 20 | Beat This! peaks, a single fitted period, P95 residual, phase steps, median drift, five Allan scales where available, downbeat regularity, coverage and mel onset autocorrelation | 20 ms resolution. Missing beats use rounded interval counts. Unannotated whole-beat slips, half-time and tracker errors can confound the clock. |
| Harmony | 15 | Interpolated spectral peaks, circular tuning and local deviation, major/minor concentration, triad and bass support, low chord flicker | Western twelve-tone template assumptions. No target-key reward. Rich extensions may be penalized. |
| Arrangement | 15 | Approximately four-bar blocks pooling timbre, flux and chroma. Contrast gates the entire pillar. Duration of active music, changes, recurrence after contrast, repetition and ending risk | Boundaries are candidates. The model cannot certify a missing chorus, lyrical form or a good artistic ending. |
| Signal | 15 | Flat runs near full scale, 4x interpolated peak margin, short gaps, DC, high-band retention and active coverage | Overs indicate delivery risk. Sharp jumps are diagnostic only. Intentional silences can trigger gap flags. |
| Mix | 12 | K-weighted gated PLR, short-block dynamic spread, mono fold-down losses and high/mid balance | Approximate engineering targets. The meter is not certified. |
| Performance | 10 | Salience, persistence and leaps of a predominant harmonic ridge plus short-term normalized timbre instability | Mixed-source proxy. No isolated singer, phoneme, identity or naturalness determination. A dense arrangement can cause changes of dominant instrument. |
| Editing | 13 | Marker demand on alternating beats and held-out P95, energy mismatches for eight-bar jumps in both directions, 20 ms joins, plus actual Rubber Band stretches and transpositions | Markers are greedy, not globally minimal. Held-out beats share tracker and global grid. Cut tests use level continuity, not musical appropriateness. |

The transform probe concatenates four seconds centered at 20%, 50% and 80% of each song. FFmpeg Rubber Band performs ±5% tempo and ±2 semitone pitch operations separately. The metric compares strong spectral bands at mapped time and frequency, excludes edge frames and compensates common gain and latency. These tests characterize one processing chain. They do not measure every DAW or guarantee perceptual equivalence. All other measurement passes span the original duration without a 150-second cap. The overlap and duration of the underlying songs vary.

## Interpreting rank

All models have three takes in each of six briefs. Rank the mean of 18 unrounded Core sums, tying at two displayed decimals. For v2.3 the baseline is the published conditioned score. It includes requested BPM/key and a native-stem gate. The new Core does not. Absolute changes are rubric effects, not model improvements.

For 10,000 bootstrap replicates (seed 31001), draw six shared briefs with replacement and independently draw three takes with replacement for each sampled brief and model. Report percentile ranges, not significance claims. The small number of briefs limits generalization. Bootstrap first-place frequency includes ties. The omission tables report means with one brief left out or the remaining points scaled to 100 after excluding a pillar. Neither the codec nor the musical brief can be cleanly disentangled from other factors in this release. Preserve all short outputs in the primary analysis.
