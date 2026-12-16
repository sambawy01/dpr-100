# DPR-100 v3 Beta 3

[Protocol](protocol.md) · [Results](results/README.md) · [Provisional model comparison](results/comparison.csv) · [Track audit](results/tracks.csv) · [Reference audit](results/references.csv)

Beta 2 is locked locally at 1ce9a2f with tag v3-beta2-baseline. Commit 30f2f52 specifies the timing rules before ranking. The development data are the same 162 mixes across six briefs and 39 production music releases from two composers. No additional generators, stem exports or producer judgments entered this comparison.

## Three beat estimators

1. Beat This! small0. Reuse the exact 50 Hz neural detections in the frozen Beta 2 evidence, matched by SHA-256. The neural network is unchanged.
2. Essentia RhythmExtractor2013 multifeature. Decode each original file in full with FFmpeg to 44.1 kHz mono floats. Use the multifeature method with default tempo limits. This is a third-party dependency. Check [Essentia licensing](https://essentia.upf.edu/licensing_information.html) before redistribution or commercial integration.
3. Independent dynamic programming implementation. Derive an attack curve from neighborhood-whitened positive log spectral flux at 100 Hz. Pick a period from 30–100 frames using autocorrelation at the candidate, double and triple lags with a broad prior around 120 BPM. Trace a variable-period path over the entire song. See [engines.py](engines.py).

These are three algorithms, including one neural model. They share audio and may make correlated errors. No BPM target, prompt, artist or model identity enters [fusion](ensemble.py).

## What the score measures

For each pair compute 2 × matches / total detections, using chronological one-to-one matches within 55 ms. Do not align away tempo octaves or phase. Use the most consistent pair. Ties follow neural, multifeature, DP order. For each matched event take the mean of the two times or the median of three if the remaining tracker agrees within 55 ms of the mean. Reject unsupported beats. This can hide irregular events, so a consensus alone cannot certify the absence of defects.

Split the song into equal regions near eight seconds long. Coverage is the fraction with at least four matched events and local agreement of at least 0.6. Contrast compares average clipped flux in a ±30 ms neighborhood at consensus times to the average at ±110 ms and ±160 ms offsets. The weaker of global agreement, coverage and clipped (contrast − 1)/0.30 sets support. At least 24 matches and support of 0.70 are required. High support requires 0.90 and a third vote on 70% of matches. Otherwise an accepted observation has moderate support. These are thresholds for pulse evidence. They have no probabilistic calibration.

Apply Beta 2 adaptive timing on the consensus path. Only the timing component changes. Every fourth detection is supplied to the legacy routine that also calculates bar diagnostics. Its bar output does not enter the timing grade. Structure, editing and the other four pillars retain their original values, including any existing dependencies on the old grid. The two-catalog comparison uses identical treatment. No changes to control scores, source separation or the blinded study.

## Uncertainty and reporting

- A missing observation has blank timing and observed Core. The provisional 18-track model mean carries Beta 2 Core for missing tracks, including in reference comparisons. This preserves coverage and may preserve earlier errors. Lower and upper columns replace missing timing with 0 and 20 respectively. These extreme bounds are separate from bootstrap sampling uncertainty.
- Matched columns retain the same brief and take indices across all nine models wherever all qualify. These are slots, not identical generations. This subset can favor easy material. The high-only fallback comparison keeps Beta 2 wherever confidence is below high.
- The paired bootstrap uses 10,000 draws, seed 31001, resampling briefs and then takes independently per model, with shared catalog draws for reference results. Intervals are exploratory without multiplicity correction. Competition ranks use means rounded to two decimals.

## Phase and lab

The lab includes the 28 Beta 2 rendered timelines plus 48 new combinations of four tempi, two accent cycles (3 and 4), drums or soft attacks, and steady, displaced or ramped grids. Compare raw beats with known timestamps within 70 ms. Negative timestamps outside the jitter recording are excluded. All F1 results include abstentions. [Step pairs](results/steps.csv) measure the effect of a persistent 140 ms offset, conditional on both variants scoring. [Single-engine tests](results/stress.csv) inject a half-rate or +140 ms error in each of three timestamp streams for all AI tracks while holding the audio unchanged. Their comparator is the unmodified ensemble, not ground truth.

The shared offbeat failure in the legacy lab motivated an additional [phase diagnostic](phase.py) after commit 6187424. It measures rises of at least 6 dB between adjacent 60 ms windows in the 35–140 Hz band within 20 ms of a beat or its midpoint to the next beat. Only intervals within 25% of the median count. At least 16 are required. At least 60% support and a margin of 25 percentage points identify a dominant candidate. Competing indicates that the midpoint has stronger low-end accents. Syncopated bass may lead to false flags. Unknown means insufficient contrast or evidence. The diagnostic neither changes the timing score nor substitutes the alternative phase in the original validation. Never infer bar one or export an automatic DAW grid from confidence alone.

## Reproduction

Use Python 3.12 and the [Beta 2 dependencies and original sources](../beta2/README.md). Install the additional packages in an isolated environment. Use the pinned Beat This! model files under ../models. Recreate ../b2lab with beta2.lab if absent. The source and reference folders and neural model files remain outside Git. Set the parent path to a fresh workspace for new experiments.

```sh
python -m pip install essentia==2.1b6.dev1389 six==1.17.0
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c beta3/baseline.sha256
mkdir -p ../b3report
python -m beta3.engines .. ../b3raw
python -m beta3.lab .. ../b3report
python -m beta3.phase .. ../b3raw ../b3report
python -m beta3.report ../b3raw ../b3report
python -m beta3.diagnostics ../b3raw ../b3report
python -m unittest discover -s tests -v
```

[GPU_lab.ipynb](GPU_lab.ipynb) is a standalone Colab replay of the neural component of the 48 new probes with CPU-side ensemble scoring. It requires CUDA kernel evidence before exporting a CSV. Regenerate via python -m beta3.notebook. The recorded results used CPU. The GPU runtime was unavailable behind Colab sign-in.
