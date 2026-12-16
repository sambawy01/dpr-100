# Evidence inventory

Entries count CSV data rows or top-level JSON items. Rows can describe repeated conditions, controls or aggregates. They do not count independent songs. Use the headers to trace each measurement.

| Data | Entries | Fields or shape |
|---|---:|---|
| [alpha/results/by_brief.csv](../alpha/results/by_brief.csv) | 6 | scenario, ace_xl, diffrhythm_2, elevenlabs_v25, heartmula_3b, lyria_35, lyria_4, minimax_music3, suno_61, yue2_3b |
| [alpha/results/contrasts.csv](../alpha/results/contrasts.csv) | 36 | a, b, gap, low, high |
| [alpha/results/exclude_brief.csv](../alpha/results/exclude_brief.csv) | 6 | scenario, ace_xl, diffrhythm_2, elevenlabs_v25, heartmula_3b, lyria_35, lyria_4, minimax_music3, suno_61, yue2_3b |
| [alpha/results/exclude_pillar.csv](../alpha/results/exclude_pillar.csv) | 7 | scenario, ace_xl, diffrhythm_2, elevenlabs_v25, heartmula_3b, lyria_35, lyria_4, minimax_music3, suno_61, yue2_3b |
| [alpha/results/measurements.json](../alpha/results/measurements.json) | 162 | JSON object |
| [alpha/results/ranking.csv](../alpha/results/ranking.csv) | 9 | model, legacy, old_rank, alpha, new_rank, sd, boot_lo, boot_hi, first_pct, best_loo, worst_loo, wins, timing, harmony, arrangement, signal, mix, performance, editing |
| [alpha/results/subsets.csv](../alpha/results/subsets.csv) | 18 | scenario, model, kept, alpha |
| [alpha/results/tracks.csv](../alpha/results/tracks.csv) | 162 | track, model, genre, take, legacy, alpha, timing, harmony, arrangement, signal, mix, performance, editing |
| [alpha2/results/brief.csv](../alpha2/results/brief.csv) | 6 | scenario, ace_xl, diffrhythm_2, elevenlabs_v25, heartmula_3b, lyria_35, lyria_4, minimax_music3, suno_61, yue2_3b |
| [alpha2/results/ceilings.csv](../alpha2/results/ceilings.csv) | 7 | pillar, a1, a2, within_one_pct |
| [alpha2/results/changes.csv](../alpha2/results/changes.csv) | 9 | model, timing, harmony, arrangement, signal, mix, performance, editing |
| [alpha2/results/contrasts.csv](../alpha2/results/contrasts.csv) | 36 | a, b, gap, lo, hi |
| [alpha2/results/controls.csv](../alpha2/results/controls.csv) | 9 | model, bpm_hits, key_hits, mean_duration_error_s |
| [alpha2/results/measurements.json](../alpha2/results/measurements.json) | 162 | JSON object |
| [alpha2/results/omit_brief.csv](../alpha2/results/omit_brief.csv) | 6 | scenario, ace_xl, diffrhythm_2, elevenlabs_v25, heartmula_3b, lyria_35, lyria_4, minimax_music3, suno_61, yue2_3b |
| [alpha2/results/omit_pillar.csv](../alpha2/results/omit_pillar.csv) | 9 | scenario, ace_xl, diffrhythm_2, elevenlabs_v25, heartmula_3b, lyria_35, lyria_4, minimax_music3, suno_61, yue2_3b |
| [alpha2/results/ranking.csv](../alpha2/results/ranking.csv) | 9 | model, a1, rank1, a2, rank2, move, lo, hi, first_pct, brief_wins, loo_best, loo_worst, uncertain, timing, harmony, arrangement, signal, mix, performance, editing |
| [alpha2/results/replace_a1_structure_only.csv](../alpha2/results/replace_a1_structure_only.csv) | 1 | scenario, ace_xl, diffrhythm_2, elevenlabs_v25, heartmula_3b, lyria_35, lyria_4, minimax_music3, suno_61, yue2_3b |
| [alpha2/results/signal_sensitivity.csv](../alpha2/results/signal_sensitivity.csv) | 9 | model, dc_penalty, peak_penalty, without_dc, without_both |
| [alpha2/results/subsets.csv](../alpha2/results/subsets.csv) | 18 | exclude, model, n, score |
| [alpha2/results/tracks.csv](../alpha2/results/tracks.csv) | 162 | track, model, genre, take, alpha1, alpha2, timing, harmony, arrangement, signal, mix, performance, editing, uncertain, short, clock_bpm, bpm_hit, key_hit, duration_error |
| [alpha3/results/alpha3.csv](../alpha3/results/alpha3.csv) | 9 | model, rank, mean, lo, hi, first_pct, loo_best, loo_worst, timing, harmony, structure, signal, mix, performance, editing |
| [alpha3/results/alpha3_brief.csv](../alpha3/results/alpha3_brief.csv) | 6 | scenario, ace_xl, diffrhythm_2, elevenlabs_v25, heartmula_3b, lyria_35, lyria_4, minimax_music3, suno_61, yue2_3b |
| [alpha3/results/alpha3_contrasts.csv](../alpha3/results/alpha3_contrasts.csv) | 36 | a, b, gap, lo, hi |
| [alpha3/results/alpha3_omit.csv](../alpha3/results/alpha3_omit.csv) | 7 | scenario, ace_xl, diffrhythm_2, elevenlabs_v25, heartmula_3b, lyria_35, lyria_4, minimax_music3, suno_61, yue2_3b |
| [alpha3/results/calibration.csv](../alpha3/results/calibration.csv) | 18 | bpm, depth_ms, actions, residual_ms |
| [alpha3/results/comparison.csv](../alpha3/results/comparison.csv) | 9 | model, alpha2, alpha3, dpr_c, alpha2_rank, alpha3_rank, dpr_c_rank, wave_n, warp_n, side_n, bpm_hit_n, key_hit_n, short_n, uncertain_n, best_match_n, lift_vs_wrong_brief |
| [alpha3/results/cross_brief.csv](../alpha3/results/cross_brief.csv) | 972 | track, test_brief, matched, dpr_c, tempo, key, meter, chords, style, arrangement, duration, lyrics, vocal, production |
| [alpha3/results/dpr_c.csv](../alpha3/results/dpr_c.csv) | 9 | model, rank, mean, lo, hi, first_pct, loo_best, loo_worst, tempo, key, meter, chords, style, arrangement, duration, lyrics, vocal, production |
| [alpha3/results/dpr_c_brief.csv](../alpha3/results/dpr_c_brief.csv) | 6 | scenario, ace_xl, diffrhythm_2, elevenlabs_v25, heartmula_3b, lyria_35, lyria_4, minimax_music3, suno_61, yue2_3b |
| [alpha3/results/dpr_c_contrasts.csv](../alpha3/results/dpr_c_contrasts.csv) | 36 | a, b, gap, lo, hi |
| [alpha3/results/dpr_c_omit.csv](../alpha3/results/dpr_c_omit.csv) | 10 | scenario, ace_xl, diffrhythm_2, elevenlabs_v25, heartmula_3b, lyria_35, lyria_4, minimax_music3, suno_61, yue2_3b |
| [alpha3/results/evidence.json](../alpha3/results/evidence.json) | 162 | JSON object |
| [alpha3/results/sensitivity.csv](../alpha3/results/sensitivity.csv) | 10 | scenario, ace_xl, diffrhythm_2, elevenlabs_v25, heartmula_3b, lyria_35, lyria_4, minimax_music3, suno_61, yue2_3b |
| [alpha3/results/tracks.csv](../alpha3/results/tracks.csv) | 162 | track, model, genre, take, division, alpha2, alpha3, cheap, expensive, waveform_only, timing, harmony, signal, mix, performance, editing, structure, wave, warp, side, dpr_c, tempo, key, meter, chords, style, arrangement, duration, lyrics, vocal, production, bpm_hit, key_hit, estimated_key, key_margin, tempo_error_pct, genre_match, instruments_match, ordered_cues, percussion_dip, recognized_tokens, voice_match, observed_bars, seconds_error, other_mean, best_match, short, uncertain |
| [alpha4/results/comparison.csv](../alpha4/results/comparison.csv) | 9 | model, core3, core4, c3, matched3, c4, core3_rank, core4_rank, c3_rank, matched3_rank, c4_rank, harmony_change, performance_change, timing_change, structure_change, key_changed, support_changed, uncertain, control_coverage_effect, control_input_effect |
| [alpha4/results/contrasts.csv](../alpha4/results/contrasts.csv) | 90 | endpoint, model, minus, gap, lo, hi |
| [alpha4/results/cross_brief.csv](../alpha4/results/cross_brief.csv) | 972 | track, test_brief, matched, c4, tempo, key, meter, chords, style, arrangement, duration, lyrics, vocal, production |
| [alpha4/results/defects.csv](../alpha4/results/defects.csv) | 36 | defect, dose, metric, reading |
| [alpha4/results/evidence.json](../alpha4/results/evidence.json) | 162 | JSON object |
| [alpha4/results/masking.csv](../alpha4/results/masking.csv) | 5 | bed_to_lead, dropouts, ms, frames_above_6dB_pct, performance, events_over_9dB |
| [alpha4/results/neutrality.csv](../alpha4/results/neutrality.csv) | 27 | root, case, baseline, variant, delta, within, largest, timing, harmony, arrangement, signal, mix, performance, editing |
| [alpha4/results/omissions.csv](../alpha4/results/omissions.csv) | 171 | endpoint, removed, model, mean, rank |
| [alpha4/results/response.csv](../alpha4/results/response.csv) | 6 | defect, metric, rho, first_rise_from_zero, inversions |
| [alpha4/results/retrieval.csv](../alpha4/results/retrieval.csv) | 22 | version, component, strict_wins, ties_for_best, n |
| [alpha4/results/tracks.csv](../alpha4/results/tracks.csv) | 162 | track, model, brief, take, core3, core4, c3, matched3, c4, timing, harmony, signal, mix, performance, editing, structure, tempo, key, meter, chords, style, arrangement, duration, lyrics, vocal, production, timing_change, harmony_change, structure_change, signal_change, mix_change, performance_change, editing_change, bpm_hit, key_hit, estimated_key, key_margin, tempo_error_pct, genre_match, instruments_match, ordered_cues, percussion_dip, recognized_tokens, voice_match, observed_bars, seconds_error, key_changed, support_changed, uncertain, wave, warp, side |
| [alpha4/results/vibrato.csv](../alpha4/results/vibrato.csv) | 9 | lead_hz, depth_cents, core, delta, harmony_change, timing, harmony, arrangement, signal, mix, performance, editing |
| [alpha5/results/challenge.csv](../alpha5/results/challenge.csv) | 648 | track, ms, original, injected |
| [alpha5/results/comparison.csv](../alpha5/results/comparison.csv) | 9 | model, core4, core5, c5, pitch_only, gaps_only, no_harmony, no_continuity, harmony_delta, continuity_delta, core4_rank, core5_rank, c5_rank, pitch_only_rank, gaps_only_rank, no_harmony_rank, no_continuity_rank, delta, delta_lo, delta_hi, best_omit, worst_omit, hard, band |
| [alpha5/results/contrasts.csv](../alpha5/results/contrasts.csv) | 36 | a, b, gap, lo, hi |
| [alpha5/results/evidence.json](../alpha5/results/evidence.json) | 162 | JSON object |
| [alpha5/results/holes.csv](../alpha5/results/holes.csv) | 105 | hz, bed, ratio, ms, expected, hits, extra, points |
| [alpha5/results/modulation.csv](../alpha5/results/modulation.csv) | 18 | kind, cents, harmony, windows, median, p90, over12 |
| [alpha5/results/neutrality.csv](../alpha5/results/neutrality.csv) | 45 | group, case, old, new, old_delta, delta, within, harmony, performance, narrow |
| [alpha5/results/overlay.csv](../alpha5/results/overlay.csv) | 162 | track, hz, rate, cents, straight, straight_harmony, vibrato, vibrato_harmony, change |
| [alpha5/results/tracks.csv](../alpha5/results/tracks.csv) | 162 | track, model, brief, core4, core5, c5, harmony_delta, continuity_delta, no_harmony, no_continuity, pitch_only, gaps_only, broadband, narrow, timing, harmony, structure, signal, mix, performance, editing |
| [alpha6/results/attenuation.csv](../alpha6/results/attenuation.csv) | 30 | periodic, db, score, alpha5, alpha6, charged |
| [alpha6/results/challenge.csv](../alpha6/results/challenge.csv) | 3240 | track, block, ms, start, depth, alpha5, alpha6, charged, original_alpha5, original_alpha6, original_charged, excerpt_delta |
| [alpha6/results/comparison.csv](../alpha6/results/comparison.csv) | 9 | model, core5, delivered5, additive6, core6, c6, rms, geo_old_continuity, geo_prepared, intermediate, strict, half_rate, double_rate, charge_trains, core5_rank, delivered5_rank, additive6_rank, core6_rank, c6_rank, rms_rank, geo_old_continuity_rank, geo_prepared_rank, intermediate_rank, strict_rank, half_rate_rank, double_rate_rank, charge_trains_rank, delta, lo, hi, omit_best, omit_worst, perfect, timing, harmony, structure, signal, mix, performance, editing |
| [alpha6/results/contrasts.csv](../alpha6/results/contrasts.csv) | 36 | a, b, gap, lo, hi |
| [alpha6/results/distribution.csv](../alpha6/results/distribution.csv) | 12 | metric, cap, mean, median, exact, display, within_one_percent, at_least_90pct |
| [alpha6/results/evidence.json](../alpha6/results/evidence.json) | 162 | JSON object |
| [alpha6/results/localization.csv](../alpha6/results/localization.csv) | 25 | block, depth, width, n, alpha5, alpha6, charged, original_alpha5, original_alpha6, original_charged |
| [alpha6/results/neutrality.csv](../alpha6/results/neutrality.csv) | 80 | group, case, status, score, delta, within, additive, timing, harmony, signal, mix, performance, editing, structure |
| [alpha6/results/omit.csv](../alpha6/results/omit.csv) | 63 | omit, model, score, rank |
| [alpha6/results/tracks.csv](../alpha6/results/tracks.csv) | 162 | track, model, brief, core5, delivered5, additive6, core6, c6, old_continuity, timing, harmony, signal, mix, performance, editing, structure, rms, geo_old_continuity, geo_prepared, intermediate, strict, half_rate, double_rate, charge_trains, cues, trains, narrow, rate |
| [alpha7/results/challenge.csv](../alpha7/results/challenge.csv) | 4536 | track, block, ms, start, depth, a6, a6_charged, a7, a7_charged, original_a6, original_a6_charged, original_a7, original_a7_charged |
| [alpha7/results/codec.csv](../alpha7/results/codec.csv) | 648 | track, ms, a6, a6_charged, a7, a7_charged, original_a6, original_a6_charged, original_a7, original_a7_charged |
| [alpha7/results/comparison.csv](../alpha7/results/comparison.csv) | 9 | model, core6, core7, c7, pitch_only, gaps_only, include_all, omit_trains, joint_only, no_continuity, no_pitch, additive, core6_rank, core7_rank, c7_rank, pitch_only_rank, gaps_only_rank, include_all_rank, omit_trains_rank, joint_only_rank, no_continuity_rank, no_pitch_rank, additive_rank, delta, delta_lo, delta_hi, lo, hi, omit_best, omit_worst, timing, harmony, structure, signal, mix, performance, editing, prior_pitch, prior_continuity |
| [alpha7/results/contrasts.csv](../alpha7/results/contrasts.csv) | 36 | a, b, gap, lo, hi |
| [alpha7/results/distribution.csv](../alpha7/results/distribution.csv) | 6 | metric, cap, mean, median, exact, display, within_one_percent, at_least_90pct |
| [alpha7/results/envelopes.csv](../alpha7/results/envelopes.csv) | 32 | bed, period_ms, case, continuity, candidates, charged, targets, matches |
| [alpha7/results/evidence.json](../alpha7/results/evidence.json) | 162 | JSON object |
| [alpha7/results/localization.csv](../alpha7/results/localization.csv) | 7 | block, depth, n, a6, a6_charged, a7, a7_charged, original_a6, original_a6_charged, original_a7, original_a7_charged |
| [alpha7/results/neutrality.csv](../alpha7/results/neutrality.csv) | 88 | group, case, score, windows, delta, within, timing, structure, signal, mix, editing, harmony, performance |
| [alpha7/results/pitch.csv](../alpha7/results/pitch.csv) | 36 | shape, cents, am, harmony, windows, median, p90, over12 |
| [alpha7/results/tracks.csv](../alpha7/results/tracks.csv) | 162 | track, model, brief, core6, core7, c7, timing, harmony, structure, signal, mix, performance, editing, prior_pitch, prior_continuity, pitch_only, gaps_only, include_all, omit_trains, joint_only, no_continuity, no_pitch, additive, windows, narrow, broadband, periodic, unilateral |
| [alpha7/results/tremolo.csv](../alpha7/results/tremolo.csv) | 162 | track, hz, depth, a6_pitch, a6_continuity, a7_pitch, a7_continuity, wet_a6_pitch, wet_a6_continuity, wet_a7_pitch, wet_a7_continuity |
| [beta1/results/catalog_summary.csv](../beta1/results/catalog_summary.csv) | 2 | artist, n, core, timing, harmony, structure, signal, mix, performance, editing, omit_timing |
| [beta1/results/comparison.csv](../beta1/results/comparison.csv) | 9 | model, core_rank, core, relative_rank, relative, lo, hi, first_pct, macLeod, buckley, timing_relative, harmony_relative, structure_relative, signal_relative, mix_relative, performance_relative, editing_relative, omit_timing_relative, macLeod_rank, buckley_rank |
| [beta1/results/contrasts.csv](../beta1/results/contrasts.csv) | 36 | a, b, gap, lo, hi |
| [beta1/results/packet.json](../beta1/results/packet.json) | 3 | JSON object |
| [beta1/results/references.csv](../beta1/results/references.csv) | 39 | artist, title, sha256, seconds, core, timing, structure, signal, mix, editing, harmony, performance |
| [beta1/results/tracks.csv](../beta1/results/tracks.csv) | 162 | track, model, brief, dpr_c, core, macLeod, buckley, relative, timing_relative, harmony_relative, structure_relative, signal_relative, mix_relative, performance_relative, editing_relative, omit_timing_relative |
| [beta1/results/validation.json](../beta1/results/validation.json) | 5 | JSON object |
| [beta2/results/audio.csv](../beta2/results/audio.csv) | 28 | case, hz, beats, fixed, adaptive, decision, support, spread, local_p50, local_p90, local, abrupt, weight |
| [beta2/results/comparison.csv](../beta2/results/comparison.csv) | 9 | model, changed, core1, core1_rank, ref1, ref1_rank, core2, core2_rank, ref2, ref2_rank, half, half_rank, macLeod, macLeod_rank, buckley, buckley_rank, fixed, fixed_rank, adaptive, adaptive_rank, core_delta, core_lo, core_hi, ref_delta, ref_lo, ref_hi |
| [beta2/results/contrasts.csv](../beta2/results/contrasts.csv) | 36 | a, b, core2, core2_lo, core2_hi, ref2, ref2_lo, ref2_hi |
| [beta2/results/evidence.json](../beta2/results/evidence.json) | 201 | JSON object |
| [beta2/results/perturbed.csv](../beta2/results/perturbed.csv) | 324 | track, shift, fixed, adaptive, decision, support, spread, local_p50, local_p90, local, abrupt, weight |
| [beta2/results/references.csv](../beta2/results/references.csv) | 39 | artist, title, sha, core1, core2, half, fixed, adaptive, decision, support, spread, local_p50, local_p90, local, abrupt, weight, jitter, coverage |
| [beta2/results/synthetic.csv](../beta2/results/synthetic.csv) | 330 | bpm, n, case, frame_ms, fixed, adaptive, decision, support, spread, local_p50, local_p90, local, abrupt, weight |
| [beta2/results/tracks.csv](../beta2/results/tracks.csv) | 162 | track, model, brief, dpr_c, sha, core1, core2, half, fixed, adaptive, decision, support, spread, local_p50, local_p90, local, abrupt, weight, jitter, coverage, ref1, ref2, macLeod, buckley |
| [beta3/results/comparison.csv](../beta3/results/comparison.csv) | 9 | model, high, accepted, common, observed_mean, core2, core2_rank, provisional, provisional_rank, ref2, ref2_rank, ref3, ref3_rank, lower, upper, matched, matched_rank, matched_old, matched_old_rank, high_only_fallback, high_only_fallback_rank, delta, delta_lo, delta_hi |
| [beta3/results/contrasts.csv](../beta3/results/contrasts.csv) | 36 | a, b, provisional, provisional_lo, provisional_hi, ref3, ref3_lo, ref3_hi |
| [beta3/results/events.json](../beta3/results/events.json) | 201 | JSON object |
| [beta3/results/lab.csv](../beta3/results/lab.csv) | 76 | group, bpm, meter, texture, case, sha, truth, neural_f1, multi_f1, dp_f1, consensus_f1, old, pair, neural_multi, neural_dp, multi_dp, third, coverage, lift, support, confidence, timing |
| [beta3/results/lab_events.json](../beta3/results/lab_events.json) | 76 | JSON object |
| [beta3/results/phase.csv](../beta3/results/phase.csv) | 76 | sha, group, case, on, between, flag, raw, alternative |
| [beta3/results/references.csv](../beta3/results/references.csv) | 39 | artist, title, sha, core2, core3_observed, provisional, lower, upper, beta2_timing, pair, neural_multi, neural_dp, multi_dp, third, coverage, lift, support, confidence, timing, phase, on, between |
| [beta3/results/steps.csv](../beta3/results/steps.csv) | 20 | group, bpm, meter, texture, fixed, step, delta |
| [beta3/results/stress.csv](../beta3/results/stress.csv) | 972 | track, engine, fault, before, after, affected_pair, agreement, timing_delta |
| [beta3/results/tracks.csv](../beta3/results/tracks.csv) | 162 | track, model, brief, dpr_c, sha, core2, core3_observed, provisional, lower, upper, beta2_timing, pair, neural_multi, neural_dp, multi_dp, third, coverage, lift, support, confidence, timing, phase, on, between, ref2, ref3 |
| [beta3/results/validation.csv](../beta3/results/validation.csv) | 11 | group, confidence, n, neural_f1, multi_f1, dp_f1, consensus_f1, below_80 |
| [beta4/results/comparison.csv](../beta4/results/comparison.csv) | 9 | model, rank3, rank4, beta3, beta4, delta, fallback, shifted, bars, reference_win |
| [beta4/results/contrasts.csv](../beta4/results/contrasts.csv) | 36 | first, second, gap, lo, hi |
| [beta4/results/events.json](../beta4/results/events.json) | 201 | JSON object |
| [beta4/results/lab.csv](../beta4/results/lab.csv) | 76 | sha, group, case, texture, actual, phase, on, between, meter, rotation, source, b3, b4, neural_db, db_f1 |
| [beta4/results/references.csv](../beta4/results/references.csv) | 39 | artist, title, sha, confidence, phase, on, between, meter, rotation, source, anchor_count, timing3, timing4, fallback, beta3, beta4, delta |
| [beta4/results/stress.csv](../beta4/results/stress.csv) | 70 | case, bpm, meter, rotation, phase, beat, bar, anchors |
| [beta4/results/tracks.csv](../beta4/results/tracks.csv) | 162 | track, model, brief, dpr_c, sha, confidence, phase, on, between, meter, rotation, source, anchor_count, timing3, timing4, fallback, beta3, beta4, delta, reference_win |
| [beta5/results/calibration.json](../beta5/results/calibration.json) | 13 | JSON array |
| [beta5/results/events.json](../beta5/results/events.json) | 201 | JSON object |
| [beta5/results/summary.csv](../beta5/results/summary.csv) | 11 | group, files, minutes, anchored, eligible, no_fallback, loops, matched_ends, first_median, paired, short_median, short_within70, long_median, long_within70, improved |
| [beta5/results/tracks.csv](../beta5/results/tracks.csv) | 201 | sha, group, seconds, fallback, anchors, loops, matched_ends, first_ms, short_ms, long_ms |
| [beta51/results/adjacent.csv](../beta51/results/adjacent.csv) | 8 | first, second, low, high |
| [beta51/results/events.json](../beta51/results/events.json) | 201 | JSON object |
| [beta51/results/openings.csv](../beta51/results/openings.csv) | 39 | case, condition, anchored, added |
| [beta51/results/summary.csv](../beta51/results/summary.csv) | 11 | group, n, base, candidate, changed, carried, opening, old, new, loops, paired, short, adaptive, before, after |
| [beta51/results/tracks.csv](../beta51/results/tracks.csv) | 201 | sha, group, brief, beta50, beta51, delta, state, choice, opening, mode, old, new, short, adaptive, estimator |
| [groundtruth/results/challenge.csv](../groundtruth/results/challenge.csv) | 130 | case, channel, sample, width, hit, extra |
| [groundtruth/results/comparison.csv](../groundtruth/results/comparison.csv) | 130 | case, channel, sample, width, hit, extra, baseline_hit, baseline_extra, baseline_events |
| [groundtruth/results/cuts.csv](../groundtruth/results/cuts.csv) | 65 | case, sample, channel, width_samples, hit, extra, detections |
| [groundtruth/results/digital.csv](../groundtruth/results/digital.csv) | 65 | case, channel, width, baseline, exact, count, events |
| [groundtruth/results/forge.json](../groundtruth/results/forge.json) | 8 | JSON object |
| [groundtruth/results/grid.csv](../groundtruth/results/grid.csv) | 26 | case, insert_at, insert_samples, sha256, phase, source, confidence, timing, beat_f1, bar_f1, observed, anchors |
| [groundtruth/results/inventory.json](../groundtruth/results/inventory.json) | 13 | JSON object |
| [groundtruth/results/stereo.csv](../groundtruth/results/stereo.csv) | 39 | case, right_gain, tilt_db, tilt_tail, cancellation_db, severe_pct |
| [groundtruth/results/tones.csv](../groundtruth/results/tones.csv) | 18 | hz, mod_hz, tremolo, harmony, windows, median, p90, over12 |
