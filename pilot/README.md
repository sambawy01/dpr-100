# DPR-100 v3 pilot

The pilot adds diagnostics alongside v2.3. It does not publish scores. The baseline manifest records SHA-256 hashes for the original 108 cards, engine, prompts, aggregator and both published results at the pinned Git revision. Check it in the pilot checkout before adding new data. Keep incoming data separate from scorecards/ to preserve the historical results.

## Three-model intake

Keep original downloads unchanged. Use a private staging directory under pilot_data/ for copies named like g1_deep_house__model_a__t1.wav with the original extension. Use IDs from suite_prompts.py, three distinct model IDs and takes t1 through t3. Preserve the original filename mapping, generation order, version, prompt, parameters, seed if available, failures, costs and redistribution rights separately. Keep stems and metadata outside the mix directory. Unknown rights default to private handling.

Run from the repository root with Python 3.11, FFmpeg and ffprobe on PATH. Replace the example IDs.

```sh
mkdir -p pilot_data/mixes
python -m pilot.intake pilot_data/mixes model_a model_b model_c > pilot_data/report.json
```

An empty directory produces the 54 expected entries. Exit status 1 means missing data or items to review. The tool hashes the original bytes, probes duration and format, and decodes the complete audio to a null sink. Duration is container-reported. Identical bytes are flagged for review. Re-encoded duplicates require separate fingerprinting. A short take stays in the report and must not be silently regenerated. Decode success does not establish musical completeness or generation provenance.

## Regression suite

Install the repository's NumPy and SciPy dependencies and run the following command.

```sh
OPENBLAS_NUM_THREADS=1 python -m unittest discover -s tests -v
```

The full-length timing fixture uses 120 BPM, silence from 80 to 96 seconds and known beat indices. The test exercises the legacy tracker and checks the signed shift across the gap. On real recordings, independent beat numbering, return annotation and confidence checks are still needed. Keep this diagnostic out of published scores until validated.

## Next milestones

1. Reconcile original audio and metadata for all 162 planned slots. Keep the same six briefs for this comparison.
2. Add annotated full songs and static chord, repeated loop, missing chorus and intentional half-time controls. Verify detector confidence before scoring.
3. Evaluate the seven Core pillars with separate control, multitrack and reliability reports. Freeze candidate metrics before testing on fresh briefs.
4. Validate against blinded producer repair time and acceptance before publishing grade thresholds.
