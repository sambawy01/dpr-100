# DPR-100 expansion 01

Design locked at 990dd43 before any GPU output. The queue is a plan. A row is never evidence of a recording. The original 162 are the six-brief development panel. The new 18 briefs constitute a separate prospective panel, all with English vocals, 4/4 and a 150 s target. One more brief per original genre and two in each of six added genres bring the combined plan to 12 genres × 2 briefs × 3 takes × 9 systems. This panel does not cover changing meter, multilingual vocals or free tempo.

## Collection

Use python -m expansion.mobile at the project root to emit two stand-alone Colab notebooks one level up. Each uses an isolated environment, validates CUDA, and writes WAVs plus JSON sidecars under My Drive/DPR-100 Expansion 01. A GPU allocation or device file alone does not count as a recording. The precision may differ between GPU families. Prefer one hardware configuration per model and track changes. Review the progress file and any failure record together with the current output. A duration flag or silent take stays in the denominator. Preserve original file formats. ACE's official Diffusers pipeline normalizes internally. HeartMuLa's duration parameter is a maximum. These pipelines must be documented independently of the legacy runs.

For the seven other model labels, collect the same briefs in queue order from the real providers or exact checkpoints. Record provider, model revision, timestamp, input adaptation, audio container and native settings. Use the listed seed where supported and record the actual seed if returned. If a system returns several alternatives, retain the first three in provider order, recording group identifiers. Do not regenerate for aesthetic or technical quality. Log transport failures separately. Retain refused, malformed or unavailable slots in the audit. Never use a different model under a previous label.

## Analysis

Before pooling, verify SHA-256 hashes, inspect near-duplicates, decode each file, and review duration and sample format. Report coverage by system and distinguish generation failures from tracker abstentions. Analyze matched briefs for the same model versions first, with separate legacy and prospective estimates. Weight genres equally and briefs equally within genre, average over takes within a brief. For uncertainty resample paired genres and then paired briefs within genre, with separate take draws per system. Report all planned pairwise contrasts and uncertainty. Two briefs per genre remain sparse. If versions change, collect bridge runs on the original prompts or show separate cohorts. Do not rank a partially collected model against the legacy panel. Blinded repair time and aesthetic neutrality remain separate validation tasks.

## Suno via Forge

Run `python -m expansion.suno > /private/suno-plan.json` from the project root.
Keep the LF bytes unchanged. This creates a plan for the Forge research account,
with no network access or generation. Set SUNO_PLAN on the Forge server to that
file. See SUNO.md on the matching Voxa branch.

Use Generate pair in queue order. The provider returns two songs. The second pair
supplies take three and an excluded fourth ID. Preserve each scored WAV and JSON
using the suggested names in a new private directory. Retain the job ledger for
refusals and failed slots. Do not substitute another clip, including the fourth.
Run `python -m expansion.suno /private/collection` with NumPy and SoundFile.
Missing files and review flags produce exit 1. Invalid identity, order and hash
mismatches raise an error. A missing or different reported model needs review.
A checksum proves file consistency only. The ledger and audio still need an
independent provenance and near-duplicate check before any benchmark release.

The bridge does not change frozen results, measure repair time or award native
stems. A target tempo in a project is a transport setting, not a beat estimate.
