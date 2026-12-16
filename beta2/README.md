# DPR-100 v3 Beta 2

[Development protocol](protocol.md) · [Results](results/README.md) · [Scorer](adaptive.py) · [Lab](lab.py)

The annotated local tag v3-beta1-baseline locks 3656dd7. Commit 50f5bdb defined the first scorer and protocol before model comparison. The [trial](trial/) at 67b3629 missed both rendered ramps. Inspection showed missing beat detections around the edges. Commit 15c84e1 uses nearby intervals to evaluate short gaps and computes eligibility over windows with enough context. Two further synthetic roots were added after the revision. The original 162 tracks and both reference catalogs are development data. No human validation was added.

## Measurement

Hash and decode all 201 original files in full at 44.1 kHz stereo. Recompute spectral flux and rebuild beats from cached 50 Hz Beat This! logits and mel features. Require the fixed timing component to match within 1e−7. Reuse six other locked pillar measurements including structure and editing. Keep the 20-point timing allocation, [Core geometric formula](../alpha6/README.md), and [reference comparison](../beta1/README.md). Score the delivered mix. Keep DPR-C separate.

For each 17-beat window require all intervals within 60–140% of the fixed period. Estimate local period as the median of seven eight-beat slopes excluding the center. Predict the center timestamp from the mean of timestamps four beats earlier and later. This preserves repeating groove offsets. It is an offline interpolation test using detected beats. The detector itself has seen the full audio. Convert median and 90th percentile absolute prediction errors to the same utility as the fixed grid. Keep the five-point jitter contribution fixed.

Require at least 24 usable windows, at least 65% of possible windows usable and tracker coverage at least 75%. The spread between the 90th and 10th percentiles of local periods must reach 1.5% of the fixed period. Reject the alternative if the prediction tail exceeds 45 ms or fixed jitter exceeds 55 ms. Veto isolated interval errors over 80 ms against same-phase neighbors four and eight beats away when those neighbors span less than 55 ms. For gaps above 1.4 periods, estimate the expected return using the median of at least six nearby single intervals. Beyond four inferred beats use the global clock. Reject return deviations over 80 ms. Unsupported gaps lose window coverage. Otherwise retain the higher of the fixed score F and the following conservative blend with local score L.

    w = 0.75 × usable windows / detected beats
    timing = F + w × (L − F)

The one-sided rule can increase averages. The remaining fixed cost reflects work to set up a tempo map. The coefficient is provisional. Half-weight sensitivity halves w. Abrupt intentional edits, missed beats, events near the ends and irregular meters remain ambiguous. The method cannot establish whether slow drift is intentional. Strict fixed-tempo compliance remains a separate control concern.

## Verification and replay

Use the [Beta 1 environment](../beta1/README.md). The full-song CPU pass uses the existing cache3 and refbeats arrays keyed by audio SHA-256. For a fresh cache use alpha.beats and beta1.references as in the earlier replay instructions. The cache3 folder is produced by the [Alpha beat pass](../alpha/README.md). The lab runs fresh neural inference for new audio and reuses matching WAV hashes. Use a fresh b2lab folder for a new detector version. No Colab runtime or new model generations are needed.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c beta2/baseline.sha256
mkdir -p ../b2report
python -m beta2.replay .. ../b2raw
python -m beta2.lab .. ../b2report
python -m beta2.report ../b2raw ../b2report
python -m unittest discover -s tests -v
```

The [evidence](results/evidence.json) contains the detector timelines and fixed clocks for rechecking each decision. Model estimates average 18 tracks. Ranks tie at two decimal places. Use 10,000 paired bootstrap draws with seed 31001, resampling briefs then takes and, for the secondary comparison, reference titles within the two fixed catalogs. Intervals are exploratory, with six briefs and no multiplicity correction.
