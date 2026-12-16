# DPR-100 Beta 4 GPU validation candidate

Frozen comparator is v3-beta4-baseline at 1c15786. This directory contains a launcher and analysis plan. No measured GPU outcomes are bundled.

The prepared Cloud workspace uses google-colab-cli 0.8.1 in a private virtual environment at ../colab-venv and private job state in ../colab-state. Run beta4gpu/start.sh interactively in the shared desktop terminal. Review the Google consent screen and enter the code only in the terminal. The command requests one T4, uses Colab quota and asks the CLI to release the VM when finished. No Drive mount or uploads of private listening packages. Keep the CLI state and logs out of source control.

The worker fetches nine public GitHub release archives and 39 reference URLs, verifies hashes and decodes full stereo audio. It requires CUDA. A separate CPU comparison uses the original Beta 3 raw flux, DP and multifeature observations and Beta 4 power frames. It requires a complete 201-record output and 96 synthetic test results. The launch script assumes the existing workspace layout, baseline caches and release.json. Partial stream results remain in the private job directory.

## Rules before inference

- Substitute Beat This! final0 for small0 in the original fusion. Use BeatNet model 1 with a NumPy port of the log-frequency frontend and simple peaks as a separate check. This decoder differs from stock BeatNet DBN. Its detection quality must be assessed on the 48 paired base and offbeat variations. Report one-to-one beat and downbeat F1 with 70 ms tolerance.
- Apply Beta 4 phase logic. Require an accepted ensemble, at least 24 beats, no phase conflict and F1 of at least .70 on each pair among the proposed grid and both neural beat streams. Carry forward Beta 4 otherwise. Preserve six other pillar scores and all budget shares. Report carryovers alongside model ranks, mean differences and paired brief/take bootstrap intervals. These are exploratory sensitivity estimates.
- Compare bar anchors to independent downbeat peaks. Preserve abstentions. Agreement cannot prove correctness, particularly on real music without human labels.
- Use six-source Demucs only to compare drum pulse and stem levels. Compute CREPE pitch steps on the vocal estimate and describe two-second pitch slopes and 4–8 Hz modulation fractions where periodicity exceeds .6. An instrumental can produce spurious vocal estimates. Compare successive 10-second CLAP music embeddings for novelty. These descriptors cannot diagnose defects on their own and never change Core or DPR-C.

The launch depends on remote package and checkpoint availability, runtime authorization, quota and network access. Local smoke tests exercise data integrity, packaging, the frontend, output transport and scoring logic. End-to-end GPU execution requires an authorized Colab runtime.
