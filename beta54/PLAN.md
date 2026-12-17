# Beta 5.4 development policy

Freeze Beta 5.3 and the complete Beta 4 GPU replay separately. Use the same 201 development recordings. This is a retrospective analysis on known inputs, with the decision rule fixed before inspecting the final model means. Do not promote to the public leaderboard.

* Repeat Forge and offline JUCE edits at identical locations to isolate detector changes. Report placement, gain and DC separately. Use the same experimental 10% blend with exp(−cuts/6) on the six always available cut tests. No billing or producer-time interpretation. Report 0%, 5%, 20% and frozen timing comparisons.
* For previously measured Beta 5.1 tracks with accepted GPU fusion, use the median of the old, GPU fusion and candidate timing points only with at least .85 beat F1 to the old proposal on both new streams and at most 2 points spread on a 20-point pillar. These streams are correlated. Larger discrepancies stay with the old score and are flagged. Keep uncertain bar proposals out of edit scheduling. No bonus for an abstention. Keep all other pillars fixed.
* Use private Beatport cuts as a separate commercial distribution. No content from commercial masters in Git. Keep both producer sheets private. Do not use tiny reference groups or unreturned evaluations to tune weights.
* Split by brief and aggregate matched briefs with 10,000 bootstrap draws. Treat all pairwise intervals as descriptive. Test unchanged joins plus positive discontinuities at six levels and two sign rules. Report sensitivity separately by level. Validate bar rotation independently of grid confidence.
