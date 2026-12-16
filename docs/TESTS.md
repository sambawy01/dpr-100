# DPR-100 automated test register

110 methods in 23 modules. Run from the DPR root with the test directory and root on PYTHONPATH, plus Voxa for the engine tests. See [desktop setup](../DESKTOP.md).

Each linked test includes the input construction and exact checks. Assertion extracts below use Python syntax. Follow the source link for loops, branches, tolerances and exception paths. Test methods, synthetic variants and independent recordings are different units. See [experiment history](EXPERIMENTS.md) and [data inventory](EVIDENCE.md).

## beta5/test_engine.py · 7 checks

### [Engine.test_pickup](../beta5/test_engine.py#L13-L19)

Preserve pickup offset.

Run with `python -m unittest beta5.test_engine.Engine.test_pickup`

<details><summary>Checks</summary>

```python
self.assertEqual(bpm, 120)
self.assertEqual(edits[0]['start'], round(0.237 * SR))
self.assertEqual(compare_grid(edits[0], t, 4), {'short_ms': 0, 'long_ms': 0})
```

</details>

### [Engine.test_gap](../beta5/test_engine.py#L21-L24)

Reject a loop crossing a beat gap.

Run with `python -m unittest beta5.test_engine.Engine.test_gap`

<details><summary>Checks</summary>

```python
self.assertEqual(schedule({'beats': t, 'downbeats': [0]}, 4)[1], [])
```

</details>

### [Engine.test_no_anchors](../beta5/test_engine.py#L26-L35)

Keep ambiguous meter unknown.

Run with `python -m unittest beta5.test_engine.Engine.test_no_anchors`

<details><summary>Checks</summary>

```python
self.assertEqual(r['loops'], [])
self.assertIsNone(r['first_anchor'])
```

</details>

### [Engine.test_roundtrip](../beta5/test_engine.py#L37-L49)

Render a triple-meter loop.

Run with `python -m unittest beta5.test_engine.Engine.test_roundtrip`

<details><summary>Checks</summary>

```python
self.assertEqual(r['loops'][0]['drift_ms'], 0)
self.assertEqual(r['loops'][0]['end'], 6 * SR)
```

</details>

### [Engine.test_corruption](../beta5/test_engine.py#L51-L67)

Reject changed transport or media.

Run with `python -m unittest beta5.test_engine.Engine.test_corruption`

<details><summary>Checks</summary>

```python
self.assertRaisesRegex(ValueError, 'tempo')
self.assertRaisesRegex(ValueError, 'media')
```

</details>

### [Engine.test_external](../beta5/test_engine.py#L69-L78)

Detect differences in external dry returns.

Run with `python -m unittest beta5.test_engine.Engine.test_external`

<details><summary>Checks</summary>

```python
self.assertTrue(compare(x, io.BytesIO(wave(x)))['equal'])
self.assertFalse(compare(x, io.BytesIO(wave(y)))['equal'])
self.assertRaisesRegex(ValueError, 'format')
```

</details>

### [Engine.test_frame_boundaries](../beta5/test_engine.py#L80-L84)

Preserve terminal samples across audio buffer boundaries.

Run with `python -m unittest beta5.test_engine.Engine.test_frame_boundaries`

<details><summary>Checks</summary>

```python
np.testing.assert_array_equal(render(x), x)
```

</details>

## beta51/test_grid.py · 6 checks

### [Check.test_missing](../beta51/test_grid.py#L11-L13)

Handle empty timelines.

Run with `python -m unittest beta51.test_grid.Check.test_missing`

<details><summary>Checks</summary>

```python
self.assertEqual(tempo([], 4), (120, 'unset'))
self.assertIsNone(opening([], [], 0, []))
```

</details>

### [Check.test_recovery](../beta51/test_grid.py#L15-L22)

Require musical and acoustic evidence for beat zero.

Run with `python -m unittest beta51.test_grid.Check.test_recovery`

<details><summary>Checks</summary>

```python
self.assertEqual(opening(t, a, 4, x), 0.0)
self.assertIsNone(opening(t + 0.2, a + 0.2, 4, x))
self.assertIsNone(opening(t, a, 4, x * 0))
self.assertIsNone(opening(t, t[1::4], 4, x))
```

</details>

### [Check.test_tempo](../beta51/test_grid.py#L24-L27)

Select long, short or variable timing.

Run with `python -m unittest beta51.test_grid.Check.test_tempo`

<details><summary>Checks</summary>

```python
self.assertEqual(tempo(np.arange(100) * 0.5, 4), (120, 'long'))
self.assertEqual(tempo(np.arange(25) * 0.5, 4), (120, 'short'))
self.assertEqual(tempo(np.cumsum(np.linspace(0.4, 0.6, 150)), 4)[1], 'variable')
```

</details>

### [Check.test_half_time](../beta51/test_grid.py#L29-L39)

Recover half-time pulse.

Run with `python -m unittest beta51.test_grid.Check.test_half_time`

<details><summary>Checks</summary>

```python
self.assertEqual(g['meter'], 4)
self.assertEqual(g['bpm'], 120)
```

</details>

### [Check.test_double_time](../beta51/test_grid.py#L41-L51)

Resolve double-time evidence.

Run with `python -m unittest beta51.test_grid.Check.test_double_time`

<details><summary>Checks</summary>

```python
self.assertEqual(g['bpm'], 200)
self.assertEqual(g['meter'], 4)
```

</details>

### [Check.test_no_votes](../beta51/test_grid.py#L53-L62)

Reject unsupported bar assignments.

Run with `python -m unittest beta51.test_grid.Check.test_no_votes`

<details><summary>Checks</summary>

```python
self.assertEqual(g['choice'], 'unknown')
```

</details>

## beta52/test_mobile.py · 4 checks

### [Mobile.test_integrity](../beta52/test_mobile.py#L13-L23)

Invalidate modified and truncated checkpoints.

Run with `python -m unittest beta52.test_mobile.Mobile.test_integrity`

<details><summary>Checks</summary>

```python
self.assertEqual(scan().ok, {'a'})
self.assertFalse(scan().ok)
self.assertFalse(scan().ok)
self.assertRaises(ValueError)
```

</details>

### [Mobile.test_archive](../beta52/test_mobile.py#L25-L40)

Reassemble a simulated 299-row archive.

Run with `python -m unittest beta52.test_mobile.Mobile.test_archive`

<details><summary>Checks</summary>

```python
self.assertEqual(len(ids), 201)
self.assertEqual(len(labels), 96)
self.assertEqual(next(ns['probes']())[0], labels[0])
self.assertEqual(len(gzip.decompress((self.root / 'DPR52-events.jsonl.gz').read_bytes()).splitlines()), 299)
```

</details>

### [Mobile.test_retry](../beta52/test_mobile.py#L48-L59)

Recover from a simulated process failure.

Run with `python -m unittest beta52.test_mobile.Mobile.test_retry`

<details><summary>Checks</summary>

```python
self.assertIn('simulated interruption', ns['journal'].read_text())
self.assertIn('Attempt 2', ns['journal'].read_text())
self.assertIn('COMPLETE', ns['status'].read_text())
```

</details>

### [Mobile.test_no_gpu](../beta52/test_mobile.py#L60-L63)

Stop on missing CUDA without spending all retries.

Run with `python -m unittest beta52.test_mobile.Mobile.test_no_gpu`

<details><summary>Checks</summary>

```python
self.assertIn('STOPPED', ns['status'].read_text())
self.assertRaises(RuntimeError)
```

</details>

## groundtruth/test_lab.py · 5 checks

### [Lab.test_intent_boundary](../groundtruth/test_lab.py#L16-L23)

Test intentional recurring rests versus isolated silence.

Run with `python -m unittest groundtruth.test_lab.Lab.test_intent_boundary`

<details><summary>Checks</summary>

```python
self.assertEqual(len(locate(x)), 4)
self.assertEqual(isolated(locate(x)), [])
self.assertEqual(isolated(locate(x)), [(SR // 2, 882, 'both')])
```

</details>

### [Lab.test_matched_controls](../groundtruth/test_lab.py#L25-L31)

Match rhythmic controls while varying harmony.

Run with `python -m unittest groundtruth.test_lab.Lab.test_matched_controls`

<details><summary>Checks</summary>

```python
self.assertEqual(len(set(SUITE)), 13)
self.assertEqual(ref['edits'][1:4], static['edits'][1:4])
self.assertEqual(len(set(map(tuple, held))), 1)
self.assertEqual(len(set(map(tuple, chords))), 4)
```

</details>

### [Lab.test_localization](../groundtruth/test_lab.py#L33-L38)

Require correct time and channel.

Run with `python -m unittest groundtruth.test_lab.Lab.test_localization`

<details><summary>Checks</summary>

```python
self.assertEqual(cut_eval(x, SR, 'L', 882)['hit'], 1)
self.assertEqual(cut_eval(x, SR, 'R', 882)['hit'], 0)
self.assertEqual(cut_eval(x, SR + SR // 10, 'L', 882)['hit'], 0)
```

</details>

### [Lab.test_tones_keep_missing](../groundtruth/test_lab.py#L40-L44)

Preserve missing pitch estimates.

Run with `python -m unittest groundtruth.test_lab.Lab.test_tones_keep_missing`

<details><summary>Checks</summary>

```python
self.assertEqual(len(rows), 18)
self.assertEqual(r['harmony'] is None, r['windows'] == 0)
```

</details>

### [Lab.test_bridge](../groundtruth/test_lab.py#L46-L73)

Check TEMPU export and reject a corrupted note.

Run with `python -m unittest groundtruth.test_lab.Lab.test_bridge`

<details><summary>Checks</summary>

```python
self.assertEqual(t['beats'], list(range(0, len(mix), 29400)))
self.assertEqual(t['downbeats'], t['beats'][::4])
self.assertEqual(json.loads((folder / 'unchanged.json').read_text()), {'mute': True, 'solo': True, 'reverse': True, 'gain': True, 'volume': True, 'clips': True, 'rate': False})
self.assertEqual(digest(folder / name), sha)
self.assertRaisesRegex(ValueError, 'note mismatch')
```

</details>

## tests/test_alpha.py · 4 checks

### [TestAlpha.test_grid_return](../tests/test_alpha.py#L10-L26)

Recover known phase jumps across eight silent bars.

Run with `python -m unittest test_alpha.TestAlpha.test_grid_return`

<details><summary>Checks</summary>

```python
self.assertLess(beats(0)['phase_jump'], 1.0)
self.assertAlmostEqual(r['phase_jump'], frames * 20, delta=1)
self.assertLess(r['grid30'], 0.7)
```

</details>

### [TestAlpha.test_static_music](../tests/test_alpha.py#L28-L34)

Protect repeating phrases and static material.

Run with `python -m unittest test_alpha.TestAlpha.test_static_music`

<details><summary>Checks</summary>

```python
self.assertEqual(arrangement(dict(r, duration=160, active_ratio=1, end_db=-60, end_sample=0)), 0)
```

</details>

### [TestAlpha.test_shift](../tests/test_alpha.py#L36-L41)

Recover the imposed tuning offset.

Run with `python -m unittest test_alpha.TestAlpha.test_shift`

<details><summary>Checks</summary>

```python
self.assertAlmostEqual(stats['tuning_cents'], cents, delta=2)
```

</details>

### [TestAlpha.test_rules](../tests/test_alpha.py#L43-L48)

Check pillar totals, midpoint, ties and paired resampling.

Run with `python -m unittest test_alpha.TestAlpha.test_rules`

<details><summary>Checks</summary>

```python
self.assertEqual(sum(WEIGHTS.values()), 100)
self.assertEqual(q(40, 10, 30), 0.5)
self.assertEqual(rank(np.array([54.357, 61, 54.356])).tolist(), [2, 1, 2])
self.assertTrue(np.all(samples == samples[:, 0:1]))
```

</details>

## tests/test_alpha2.py · 8 checks

### [Alpha2.test_break](../tests/test_alpha2.py#L25-L37)

Separate breaks, skipped beats and groove from persistent slips.

Run with `python -m unittest test_alpha2.Alpha2.test_break`

<details><summary>Checks</summary>

```python
self.assertTrue(base['pulse_support'])
self.assertLess(base['grid_p90'], 2)
self.assertLess(timeline(groove=True)['grid_p90'], 3)
self.assertLess(timeline(skip=True)['grid_p90'], 3)
self.assertEqual(structure(base, sig), 15)
self.assertTrue(timeline(500)['bar_jumps'])
self.assertAlmostEqual(max((v for t, v in val['jumps'])), shift, delta=5)
self.assertLess(structure(val, sig), 15)
```

</details>

### [Alpha2.test_arrangement_and_aesthetic_invariance](../tests/test_alpha2.py#L39-L55)

Keep arrangement and aesthetic choices outside the technical penalty.

Run with `python -m unittest test_alpha2.Alpha2.test_arrangement_and_aesthetic_invariance`

<details><summary>Checks</summary>

```python
self.assertEqual(baseline['arrangement'], 15)
self.assertEqual(sum(WEIGHTS.values()), 100)
self.assertLess(scores(dict(r, peak=2))['signal'], baseline['signal'])
self.assertEqual(scores(dict(r, **profile, lufs=-30, chord_fit=0, tuning_cents=43, key_focus=0, timbre_p95=10, ridge_leaps=1, active_ratio=0.1, target_bpm=87)), baseline)
```

</details>

### [Alpha2.test_sustained_detuned_and_dissonant_chords](../tests/test_alpha2.py#L57-L63)

Distinguish continuous tonal evidence from dissonance and tuning choices.

Run with `python -m unittest test_alpha2.Alpha2.test_sustained_detuned_and_dissonant_chords`

<details><summary>Checks</summary>

```python
self.assertLess(instability(mag)['median_cents'], 1.0)
self.assertGreater(continuity(interruptions(mag, mag)), 4.9)
```

</details>

### [Alpha2.test_source_holes](../tests/test_alpha2.py#L65-L70)

Expose gaps in source evidence.

Run with `python -m unittest test_alpha2.Alpha2.test_source_holes`

<details><summary>Checks</summary>

```python
self.assertLess(continuity(interruptions(x, x)), continuity(clean))
self.assertEqual(continuity(interruptions(x, np.ones_like(x))), continuity(clean))
```

</details>

### [Alpha2.test_mono_translation](../tests/test_alpha2.py#L72-L77)

Test stereo losses on folding to mono.

Run with `python -m unittest test_alpha2.Alpha2.test_mono_translation`

<details><summary>Checks</summary>

```python
self.assertLess(translation(x, 0.6 * x)['tilt_db'], 0.001)
self.assertGreater(translation(x, y)['cancellation_db'], 1)
```

</details>

### [Alpha2.test_impulse_and_silence](../tests/test_alpha2.py#L79-L83)

Exercise transient and silent edge cases.

Run with `python -m unittest test_alpha2.Alpha2.test_impulse_and_silence`

<details><summary>Checks</summary>

```python
self.assertFalse(faults(a, SR)['impulses_s'])
self.assertEqual(faults(a, SR)['impulses_s'], [0.5])
```

</details>

### [Alpha2.test_repeat_cuts_and_quiet_break](../tests/test_alpha2.py#L85-L92)

Distinguish recurring damage from a quiet break.

Run with `python -m unittest test_alpha2.Alpha2.test_repeat_cuts_and_quiet_break`

<details><summary>Checks</summary>

```python
self.assertEqual(faults(a, sr)['impulses_s'], [])
self.assertLess(cuts(a, sr, np.arange(0, 80, 2))['loss_db'], 0.01)
```

</details>

### [Alpha2.test_false_neural_grid_flag](../tests/test_alpha2.py#L94-L98)

Challenge a falsely confident neural grid.

Run with `python -m unittest test_alpha2.Alpha2.test_false_neural_grid_flag`

<details><summary>Checks</summary>

```python
self.assertFalse(c['pulse_support'])
self.assertTrue(c['uncertain'])
```

</details>

## tests/test_alpha3.py · 8 checks

### [Alpha3.test_gain_dc_and_edges](../tests/test_alpha3.py#L10-L20)

Verify peak trim, DC removal and endpoint fades without mutating the input.

Run with `python -m unittest test_alpha3.Alpha3.test_gain_dc_and_edges`

<details><summary>Checks</summary>

```python
self.assertLess(result['gain_db'], 0)
self.assertLess(result['dc_after'], -65)
self.assertAlmostEqual(result['start_after'], 0, places=7)
self.assertEqual(result['end_after'], 0)
self.assertAlmostEqual(result['peak_after'], -0.2)
self.assertAlmostEqual(wave.mean(), 0.015)
```

</details>

### [Alpha3.test_noop](../tests/test_alpha3.py#L22-L24)

Leave a clean source untouched.

Run with `python -m unittest test_alpha3.Alpha3.test_noop`

<details><summary>Checks</summary>

```python
self.assertEqual(physical(x, 8000, -100)['actions'], 0)
```

</details>

### [Alpha3.test_gain_linearity](../tests/test_alpha3.py#L26-L33)

Keep gain corrections linear.

Run with `python -m unittest test_alpha3.Alpha3.test_gain_linearity`

<details><summary>Checks</summary>

```python
self.assertAlmostEqual(db(max(abs(y))), r['peak_after'], places=5)
```

</details>

### [Alpha3.test_stereo](../tests/test_alpha3.py#L35-L41)

Audit stereo repair behavior.

Run with `python -m unittest test_alpha3.Alpha3.test_stereo`

<details><summary>Checks</summary>

```python
self.assertTrue(all((x['energy_fraction'] == 0 for x in side_trials(a, a))))
self.assertLess(trials[2]['measured']['cancellation_db'], trials[0]['measured']['cancellation_db'])
```

</details>

### [Alpha3.test_burden](../tests/test_alpha3.py#L43-L52)

Check the cost assigned to corrective operations.

Run with `python -m unittest test_alpha3.Alpha3.test_burden`

<details><summary>Checks</summary>

```python
self.assertEqual(len(fixtures), 18)
self.assertAlmostEqual(unit * 19, 10)
self.assertFalse(grid_trials(t, c))
self.assertGreater(grid_trials(t, c)[0]['p90'], 45)
```

</details>

### [Alpha3.test_controls](../tests/test_alpha3.py#L54-L64)

Test brief adherence independently of Core.

Run with `python -m unittest test_alpha3.Alpha3.test_controls`

<details><summary>Checks</summary>

```python
self.assertEqual(sum(CAPS.values()), 100)
self.assertEqual(set(PLAN), set(REF))
self.assertEqual(key_credit(0, 0), 15)
self.assertEqual(key_credit(19, 0), 8)
self.assertEqual(key_credit(2, 0), 0)
self.assertEqual(chord_credit(obs, chords, EXT[i]), 1)
self.assertLess(chord_credit([[k, (q + 2) % 24, p] for k, q, p in obs], chords, EXT[i]), 1)
```

</details>

### [Alpha3.test_lyrics](../tests/test_alpha3.py#L66-L71)

Exercise the lyric comparison.

Run with `python -m unittest test_alpha3.Alpha3.test_lyrics`

<details><summary>Checks</summary>

```python
self.assertEqual(text_scores(text, complete)[:2], (1, 1))
self.assertEqual(text_scores(text, [{'text': 'come back home again'}])[1], 1 / 3)
self.assertEqual(text_scores(text, [{'text': 'unrelated words'}])[0], 0)
```

</details>

### [Alpha3.test_exact_target](../tests/test_alpha3.py#L73-L89)

Check an exact match to the requested controls.

Run with `python -m unittest test_alpha3.Alpha3.test_exact_target`

<details><summary>Checks</summary>

```python
self.assertAlmostEqual(sum(vals.values()), 100)
```

</details>

## tests/test_alpha3_panel.py · 3 checks

### [Panel.test_identity_and_scores](../tests/test_alpha3_panel.py#L19-L33)

Reconcile all identities and score evidence.

Run with `python -m unittest test_alpha3_panel.Panel.test_identity_and_scores`

<details><summary>Checks</summary>

```python
self.assertEqual(len(panel), 162)
self.assertEqual(len(ids), 162)
self.assertEqual(ids, {row['track'] for row in panel})
self.assertEqual(ids, set(json.loads((RESULTS / 'evidence.json').read_text())))
self.assertEqual(scores, sorted(scores))
self.assertAlmostEqual(float(row[endpoint]), sum((float(row[c]) for c in columns.split())))
```

</details>

### [Panel.test_comparison](../tests/test_alpha3_panel.py#L35-L47)

Rebuild model summaries from individual scores.

Run with `python -m unittest test_alpha3_panel.Panel.test_comparison`

<details><summary>Checks</summary>

```python
self.assertEqual(len(models), 9)
self.assertEqual({m['model'] for m in models}, {r['model'] for r in panel})
self.assertEqual(len(takes), 18)
self.assertEqual(round(mean, 2), float(model[key]))
self.assertEqual(rank, int(model[key + '_rank']))
```

</details>

### [Panel.test_alternate_briefs](../tests/test_alpha3_panel.py#L49-L62)

Evaluate controls under alternative briefs.

Run with `python -m unittest test_alpha3_panel.Panel.test_alternate_briefs`

<details><summary>Checks</summary>

```python
self.assertEqual(len(comparisons), 972)
self.assertEqual({r['test_brief'] for r in group}, briefs)
self.assertEqual(len(intended), 1)
self.assertEqual(intended[0]['test_brief'], row['genre'])
self.assertEqual(float(intended[0]['dpr_c']), float(row['dpr_c']))
self.assertEqual(int(float(row['dpr_c']) > max(others)), int(row['best_match']))
```

</details>

## tests/test_alpha4.py · 6 checks

### [Alpha4.test_baseline](../tests/test_alpha4.py#L15-L18)

Verify the common 94-point comparison budget.

Run with `python -m unittest test_alpha4.Alpha4.test_baseline`

<details><summary>Checks</summary>

```python
self.assertEqual(BUDGET, 94)
self.assertEqual(sum(DOMAINS.values()), 100)
```

</details>

### [Alpha4.test_control_coverage](../tests/test_alpha4.py#L20-L24)

Remove only source-dependent controls.

Run with `python -m unittest test_alpha4.Alpha4.test_control_coverage`

<details><summary>Checks</summary>

```python
self.assertEqual(common(row), 100)
self.assertEqual(common(dict(row, vocal=0, arrangement=0)), 100)
self.assertLess(common(dict(row, voice_match=0)), 100)
```

</details>

### [Alpha4.test_missing_data](../tests/test_alpha4.py#L26-L30)

Exercise missing evidence handling.

Run with `python -m unittest test_alpha4.Alpha4.test_missing_data`

<details><summary>Checks</summary>

```python
self.assertRaises(ValueError)
self.assertRaises(ValueError)
```

</details>

### [Alpha4.test_no_source_network](../tests/test_alpha4.py#L32-L38)

Keep the direct pipeline free of learned source masks.

Run with `python -m unittest test_alpha4.Alpha4.test_no_source_network`

<details><summary>Checks</summary>

```python
self.assertEqual(raw['voice'], raw['band'])
self.assertLess(abs(raw['clock']['bpm'] - 120), 0.1)
```

</details>

### [Alpha4.test_defect_dose](../tests/test_alpha4.py#L40-L50)

Check response to increasing defect severity.

Run with `python -m unittest test_alpha4.Alpha4.test_defect_dose`

<details><summary>Checks</summary>

```python
self.assertEqual(len(rows), 36)
self.assertEqual(len(group), 6)
self.assertTrue(np.isfinite(y).all())
self.assertGreater(y[-1], y[0])
np.testing.assert_allclose(y, [r[1] for r in group], atol=1e-06)
```

</details>

### [Alpha4.test_neutrality_accounting](../tests/test_alpha4.py#L52-L60)

Account for all intended neutrality comparisons.

Run with `python -m unittest test_alpha4.Alpha4.test_neutrality_accounting`

<details><summary>Checks</summary>

```python
self.assertEqual(len(rows), 27)
self.assertEqual({(int(r['root']), r['case']) for r in rows}, {(hz, c) for hz in [352, 400, 440] for c in CASES[1:]})
self.assertAlmostEqual(float(r['variant']) - float(r['baseline']), float(r['delta']))
self.assertEqual(int(r['within']), abs(float(r['delta'])) <= MARGIN)
```

</details>

## tests/test_alpha4_panel.py · 3 checks

### [Alpha4Panel.test_reproduction](../tests/test_alpha4_panel.py#L14-L33)

Reproduce the predecessor panel and hashes.

Run with `python -m unittest test_alpha4_panel.Alpha4Panel.test_reproduction`

<details><summary>Checks</summary>

```python
self.assertEqual(len(tracks), 162)
self.assertEqual(set(old), {r['track'] for r in tracks})
self.assertEqual({r['id']: r['sha256'] for r in inventory}, {k: v['sha'] for k, v in evidence.items()})
self.assertAlmostEqual(float(prev['alpha3']), float(row['core3']))
self.assertAlmostEqual(float(prev['dpr_c']), float(row['c3']))
self.assertAlmostEqual(common(prev), float(row['matched3']))
self.assertAlmostEqual(sum((float(row[k]) for k in DOMAINS)), float(row['core4']))
self.assertAlmostEqual(sum((float(row[k]) for k in CAPS)) * 100 / BUDGET, float(row['c4']))
self.assertLessEqual(float(row['arrangement']), 11)
self.assertLessEqual(float(row['vocal']), 3)
self.assertAlmostEqual(float(prev[k]), float(row[k]))
```

</details>

### [Alpha4Panel.test_matched](../tests/test_alpha4_panel.py#L35-L43)

Check the matched comparison across all briefs.

Run with `python -m unittest test_alpha4_panel.Alpha4Panel.test_matched`

<details><summary>Checks</summary>

```python
self.assertEqual(len(controls), 972)
self.assertEqual(len(group), 6)
self.assertEqual(match['test_brief'], row['brief'])
self.assertAlmostEqual(float(match['c4']), float(row['c4']))
```

</details>

### [Alpha4Panel.test_order](../tests/test_alpha4_panel.py#L45-L58)

Confirm aggregate ordering.

Run with `python -m unittest test_alpha4_panel.Alpha4Panel.test_order`

<details><summary>Checks</summary>

```python
self.assertEqual(len(table), 9)
self.assertEqual(len(vals), 18)
self.assertAlmostEqual(float(r[k]), means[r['model']], delta=0.00051)
self.assertEqual(place, int(r[k + '_rank']))
```

</details>

## tests/test_alpha5.py · 4 checks

### [Detectors.test_ineligible](../tests/test_alpha5.py#L9-L14)

Handle insufficient evidence.

Run with `python -m unittest test_alpha5.Detectors.test_ineligible`

<details><summary>Checks</summary>

```python
self.assertRaises(ValueError)
self.assertRaises(ValueError)
```

</details>

### [Detectors.test_vibrato_and_jitter](../tests/test_alpha5.py#L16-L25)

Separate smooth vibrato from irregular jitter.

Run with `python -m unittest test_alpha5.Detectors.test_vibrato_and_jitter`

<details><summary>Checks</summary>

```python
self.assertGreater(smooth, 14)
self.assertLess(points(40 * jitter), smooth - 2)
```

</details>

### [Detectors.test_gaps](../tests/test_alpha5.py#L27-L37)

Localize known interruptions.

Run with `python -m unittest test_alpha5.Detectors.test_gaps`

<details><summary>Checks</summary>

```python
self.assertEqual(len(events), int(duration > 0))
self.assertLessEqual(abs(events[0] - 1000), 12)
```

</details>

### [Detectors.test_channel_swap](../tests/test_alpha5.py#L39-L42)

Preserve results when channels are exchanged.

Run with `python -m unittest test_alpha5.Detectors.test_channel_swap`

<details><summary>Checks</summary>

```python
self.assertEqual(measure(a), measure(a[:, ::-1]))
```

</details>

## tests/test_alpha5_panel.py · 3 checks

### [Panel5.test_inputs](../tests/test_alpha5_panel.py#L12-L29)

Match the release inventory.

Run with `python -m unittest test_alpha5_panel.Panel5.test_inputs`

<details><summary>Checks</summary>

```python
self.assertEqual({r['id']: r['sha256'] for r in inventory}, {k: v['sha'] for k, v in evidence.items()})
self.assertEqual(len(tracks), 162)
self.assertEqual(set(evidence), {r['track'] for r in tracks})
self.assertAlmostEqual(float(row['core5']), sum((float(row[k]) for k in DOMAINS)))
self.assertAlmostEqual(float(row['c5']), float(prev[key]['c4']))
self.assertGreaterEqual(d['windows'], 30)
self.assertAlmostEqual(float(row[k]), float(original[k]))
```

</details>

### [Panel5.test_ranks](../tests/test_alpha5_panel.py#L31-L41)

Recalculate model ranks.

Run with `python -m unittest test_alpha5_panel.Panel5.test_ranks`

<details><summary>Checks</summary>

```python
self.assertEqual(len(table), 9)
self.assertEqual(len(selected), 18)
self.assertAlmostEqual(y, float(model[k]))
self.assertEqual(int(model[k + '_rank']), 1 + sum((round(float(r[k]), 2) > round(y, 2) for r in table)))
```

</details>

### [Panel5.test_replay](../tests/test_alpha5_panel.py#L43-L58)

Reconstruct score evidence.

Run with `python -m unittest test_alpha5_panel.Panel5.test_replay`

<details><summary>Checks</summary>

```python
self.assertEqual(len(cases), 45)
self.assertEqual(len(reference), 33)
self.assertFalse(reference)
self.assertEqual(len(read(OUT / 'overlay.csv')), 162)
self.assertEqual(len(read(OUT / 'challenge.csv')), 648)
self.assertEqual(int(row['within']), int(abs(float(row['delta'])) <= 2))
self.assertAlmostEqual(float(row['old_delta']), reference.pop(key), delta=0.01)
```

</details>

## tests/test_alpha6.py · 5 checks

### [Alpha6.test_scale](../tests/test_alpha6.py#L8-L14)

Check aggregation and bounds.

Run with `python -m unittest test_alpha6.Alpha6.test_scale`

<details><summary>Checks</summary>

```python
self.assertLess(core(dict(DOMAINS, mix=0)), 88)
self.assertAlmostEqual(core(dict(DOMAINS, mix=0), 1), 88)
self.assertAlmostEqual(core({k: fraction * v for k, v in DOMAINS.items()}), 100 * fraction)
self.assertRaises(ValueError)
```

</details>

### [Alpha6.test_gradation](../tests/test_alpha6.py#L16-L20)

Test graduated penalties.

Run with `python -m unittest test_alpha6.Alpha6.test_gradation`

<details><summary>Checks</summary>

```python
self.assertTrue(np.all(np.diff(series) <= 0))
self.assertGreater(len(set(series)), 5)
self.assertGreater(series[4], series[8])
```

</details>

### [Alpha6.test_rhythmic](../tests/test_alpha6.py#L22-L23)

Challenge rhythmic dips.

Run with `python -m unittest test_alpha6.Alpha6.test_rhythmic`

<details><summary>Checks</summary>

```python
self.assertTrue(all((x['score'] == 10 for x in sweep() if x['periodic'])))
```

</details>

### [Alpha6.test_event](../tests/test_alpha6.py#L25-L33)

Verify event accounting.

Run with `python -m unittest test_alpha6.Alpha6.test_event`

<details><summary>Checks</summary>

```python
self.assertEqual(len(result['events']), 1)
self.assertFalse(result['narrow'])
self.assertAlmostEqual(result['units_per_minute'], 15)
self.assertAlmostEqual(result['events'][0]['ms'], 1000, delta=3)
```

</details>

### [Alpha6.test_invalid](../tests/test_alpha6.py#L35-L39)

Reject invalid inputs.

Run with `python -m unittest test_alpha6.Alpha6.test_invalid`

<details><summary>Checks</summary>

```python
self.assertRaises(ValueError)
self.assertRaises(ValueError)
```

</details>

## tests/test_alpha6_panel.py · 4 checks

### [Alpha6Panel.test_interleaved](../tests/test_alpha6_panel.py#L13-L15)

Test interleaved recurrences.

Run with `python -m unittest test_alpha6_panel.Alpha6Panel.test_interleaved`

<details><summary>Checks</summary>

```python
self.assertEqual(repeated(events), {0, 2, 4, 5})
```

</details>

### [Alpha6Panel.test_rebuild](../tests/test_alpha6_panel.py#L17-L32)

Rebuild aggregate evidence.

Run with `python -m unittest test_alpha6_panel.Alpha6Panel.test_rebuild`

<details><summary>Checks</summary>

```python
self.assertEqual(len(rows), 162)
self.assertEqual({r['track'] for r in rows}, set(prev))
self.assertEqual(set(evidence), set(prev))
self.assertAlmostEqual(float(row['core5']), float(prev[key]['core5']))
self.assertAlmostEqual(float(row['c6']), float(prev[key]['c5']))
self.assertAlmostEqual(float(row['performance']), evidence[key]['performance'])
self.assertAlmostEqual(y, float(row['core6']))
self.assertLessEqual(y, float(row['additive6']) + 1e-09)
self.assertLessEqual(float(row['delivered5']), float(row['core5']) + 1e-09)
```

</details>

### [Alpha6Panel.test_ranking](../tests/test_alpha6_panel.py#L34-L45)

Confirm rank order.

Run with `python -m unittest test_alpha6_panel.Alpha6Panel.test_ranking`

<details><summary>Checks</summary>

```python
self.assertEqual(len(table), 9)
self.assertEqual(len(rows), 18)
self.assertAlmostEqual(float(model[k]), mean)
self.assertEqual(int(model[k + '_rank']), 1 + sum((round(float(r[k]), 2) > round(mean, 2) for r in table)))
```

</details>

### [Alpha6Panel.test_experiments](../tests/test_alpha6_panel.py#L47-L58)

Reconcile recorded stress experiments.

Run with `python -m unittest test_alpha6_panel.Alpha6Panel.test_experiments`

<details><summary>Checks</summary>

```python
self.assertEqual(len(rows), 80)
self.assertEqual(len(read(OUT / 'challenge.csv')), 3240)
self.assertEqual(len(read(OUT / 'contrasts.csv')), 36)
self.assertEqual(len(read(OUT / 'omit.csv')), 63)
self.assertEqual(len(read(OUT / 'attenuation.csv')), 30)
self.assertEqual(int(r['within']), int(abs(float(r['delta'])) <= 2))
self.assertFalse(r['within'])
```

</details>

## tests/test_alpha7.py · 7 checks

### [Signal7.test_tremolo](../tests/test_alpha7.py#L10-L16)

Protect pitch evidence under amplitude modulation.

Run with `python -m unittest test_alpha7.Signal7.test_tremolo`

<details><summary>Checks</summary>

```python
self.assertGreater(pitch(wet)['windows'], 30)
self.assertAlmostEqual(pitch(dry)['harmony'], pitch(wet)['harmony'], delta=0.1)
```

</details>

### [Signal7.test_motion](../tests/test_alpha7.py#L18-L24)

Compare smooth motion to increasing pitch jitter.

Run with `python -m unittest test_alpha7.Signal7.test_motion`

<details><summary>Checks</summary>

```python
self.assertTrue(all((r['harmony'] > 14 for r in rows if r['shape'] != 'jitter')))
self.assertTrue(np.all(np.diff(points) < 0))
self.assertGreater(points[0] - points[-1], 5)
```

</details>

### [Signal7.test_periodic_damage](../tests/test_alpha7.py#L26-L31)

Retain periodic damage on changing material.

Run with `python -m unittest test_alpha7.Signal7.test_periodic_damage`

<details><summary>Checks</summary>

```python
self.assertEqual(sum((e['train'] and e['units'] > 0 and e['digital'] for e in events)), 4)
```

</details>

### [Signal7.test_repeated_loop](../tests/test_alpha7.py#L33-L38)

Exempt a repeated identical phrase.

Run with `python -m unittest test_alpha7.Signal7.test_repeated_loop`

<details><summary>Checks</summary>

```python
self.assertEqual(sum((e['echo'] and e['units'] == 0 for e in events)), 6)
```

</details>

### [Signal7.test_unilateral](../tests/test_alpha7.py#L40-L47)

Localize damage on one channel.

Run with `python -m unittest test_alpha7.Signal7.test_unilateral`

<details><summary>Checks</summary>

```python
self.assertEqual(len(events), 1)
self.assertEqual(events[0]['channel'], channel)
self.assertEqual(events[0]['units'], 0.5)
```

</details>

### [Signal7.test_invalid](../tests/test_alpha7.py#L49-L54)

Reject invalid signals.

Run with `python -m unittest test_alpha7.Signal7.test_invalid`

<details><summary>Checks</summary>

```python
self.assertRaises(ValueError)
self.assertRaises(ValueError)
```

</details>

### [Signal7.test_smooth_cycles](../tests/test_alpha7.py#L56-L62)

Protect recurring smooth fades.

Run with `python -m unittest test_alpha7.Signal7.test_smooth_cycles`

<details><summary>Checks</summary>

```python
self.assertGreater(sum((e['fade'] for e in result['events'])), 8)
self.assertGreater(result['performance'], 9.5)
```

</details>

## tests/test_alpha7_panel.py · 5 checks

### [Alpha7Panel.test_baseline](../tests/test_alpha7_panel.py#L16-L39)

Lock the previous version and identities.

Run with `python -m unittest test_alpha7_panel.Alpha7Panel.test_baseline`

<details><summary>Checks</summary>

```python
self.assertEqual({d['id']: d['sha256'] for d in inv}, {k: v['sha'] for k, v in evidence.items()})
self.assertEqual(len(rows), 162)
self.assertEqual(set(prev), {r['track'] for r in rows})
self.assertAlmostEqual(float(r['core6']), float(old['core6']))
self.assertAlmostEqual(float(r['c7']), float(old['c6']))
self.assertGreaterEqual(v['windows'], 30)
self.assertAlmostEqual(float(r['performance']), 10 / (1 + mass * 10 / v['seconds']))
self.assertAlmostEqual(float(r['core7']), 100 * math.exp(total))
self.assertAlmostEqual(float(old[k]), float(r[k]))
```

</details>

### [Alpha7Panel.test_order](../tests/test_alpha7_panel.py#L41-L52)

Verify the ordering.

Run with `python -m unittest test_alpha7_panel.Alpha7Panel.test_order`

<details><summary>Checks</summary>

```python
self.assertEqual(len(table), 9)
self.assertEqual(len(panel), 18)
self.assertAlmostEqual(float(model[k]), mean)
self.assertEqual(int(model[k + '_rank']), 1 + sum((round(float(r[k]), 2) > round(mean, 2) for r in table)))
```

</details>

### [Alpha7Panel.test_lab_equations](../tests/test_alpha7_panel.py#L54-L61)

Recalculate lab equations.

Run with `python -m unittest test_alpha7_panel.Alpha7Panel.test_lab_equations`

<details><summary>Checks</summary>

```python
self.assertAlmostEqual(value, float(r[name]))
```

</details>

### [Alpha7Panel.test_challenges](../tests/test_alpha7_panel.py#L63-L80)

Check the full challenge matrix.

Run with `python -m unittest test_alpha7_panel.Alpha7Panel.test_challenges`

<details><summary>Checks</summary>

```python
self.assertEqual(len(challenge), 4536)
self.assertEqual(len(read(OUT / 'tremolo.csv')), 162)
self.assertEqual(len(read(OUT / 'codec.csv')), 648)
self.assertEqual(len(read(OUT / 'pitch.csv')), 36)
self.assertEqual(len(rows), 88)
self.assertEqual(len(items), 648)
self.assertEqual(sum((int(r[k]) for r in items)), int(row[k]))
self.assertEqual(int(r['within']), abs(float(r['delta'])) <= 2)
self.assertEqual(r['within'], '1')
```

</details>

### [Alpha7Panel.test_deep_and_periodic](../tests/test_alpha7_panel.py#L82-L95)

Check deep modulation and periodic fault behavior.

Run with `python -m unittest test_alpha7_panel.Alpha7Panel.test_deep_and_periodic`

<details><summary>Checks</summary>

```python
self.assertEqual(len(deep), 2)
self.assertTrue(all((row['within'] == '1' for row in deep)))
self.assertEqual(len(series), 32)
self.assertGreater(int(fixed['a7_charged']), 0.95 * int(fixed['n']))
self.assertEqual(r['targets'], r['matches'])
self.assertGreaterEqual(float(r['continuity']), 8)
```

</details>

## tests/test_beta1.py · 4 checks

### [Beta.test_design](../tests/test_beta1.py#L17-L22)

Verify the producer study design.

Run with `python -m unittest test_beta1.Beta.test_design`

<details><summary>Checks</summary>

```python
self.assertRaises(ValueError)
```

</details>

### [Beta.test_blind_pipeline](../tests/test_beta1.py#L24-L50)

Exercise blind scoring on simulated responses.

Run with `python -m unittest test_beta1.Beta.test_blind_pipeline`

<details><summary>Checks</summary>

```python
self.assertIsNone(reliability(np.ones((162, 3))))
self.assertEqual(stats['interval_alpha'], 1)
self.assertEqual(stats['repeat_mae'], 0)
self.assertGreater(stats['readiness_rho'], 0)
self.assertEqual(analyze(out, self.tracks)['status'], 'pending')
self.assertRaises(ValueError)
```

</details>

### [Beta.test_reference](../tests/test_beta1.py#L52-L60)

Check artist weighting and bootstrap consistency.

Run with `python -m unittest test_beta1.Beta.test_reference`

<details><summary>Checks</summary>

```python
self.assertEqual((a.mean() + b.mean()) / 2, 62.5)
self.assertEqual(boot.shape, (101, 9))
self.assertTrue((np.ptp(boot, axis=1) == 0).all())
self.assertTrue(np.array_equal(boot, bootstrap([a, b], 101)))
```

</details>

### [Beta.test_committed](../tests/test_beta1.py#L62-L77)

Reconcile the archived calibration outputs.

Run with `python -m unittest test_beta1.Beta.test_committed`

<details><summary>Checks</summary>

```python
self.assertEqual(len({r['sha256'] for r in refs}), 39)
self.assertEqual(len(read(folder / 'contrasts.csv')), 36)
self.assertEqual({r['track']: float(r['core']) for r in rows}, self.tracks)
self.assertAlmostEqual((a + b) / 2, float(r['relative']))
self.assertAlmostEqual(float(r['relative']), np.mean([float(t['relative']) for t in rows if t['model'] == r['model']]))
```

</details>

## tests/test_beta2.py · 4 checks

### [Beta2.test_freeze](../tests/test_beta2.py#L13-L16)

Verify frozen inputs.

Run with `python -m unittest test_beta2.Beta2.test_freeze`

### [Beta2.test_sequence](../tests/test_beta2.py#L18-L30)

Probe time series with ramps and clock changes.

Run with `python -m unittest test_beta2.Beta2.test_sequence`

<details><summary>Checks</summary>

```python
self.assertRaises(ValueError)
self.assertRaises(ValueError)
self.assertEqual(a['fixed'], a['adaptive'])
self.assertGreater(a['adaptive'], a['fixed'])
self.assertLess(a['adaptive'], a['local'])
```

</details>

### [Beta2.test_replay](../tests/test_beta2.py#L32-L53)

Reconcile 201 stored observations and paired contrasts.

Run with `python -m unittest test_beta2.Beta2.test_replay`

<details><summary>Checks</summary>

```python
self.assertEqual((len(rows), len(refs)), (162, 39))
self.assertEqual(set(evidence), {r['sha'] for r in rows + refs})
self.assertEqual(len(read(Path('beta2/results/contrasts.csv'))), 36)
self.assertEqual(r['decision'], s['decision'])
self.assertAlmostEqual(float(r['adaptive']), s['adaptive'])
self.assertGreaterEqual(s['adaptive'], s['fixed'])
self.assertLessEqual(s['adaptive'], 20)
self.assertEqual(r['track'], t['track'])
self.assertAlmostEqual(float(r['core1']), float(t['core']))
self.assertAlmostEqual(float(r['ref1']), float(t['relative']))
self.assertAlmostEqual(float(r[k]), np.mean([float(t[k]) for t in rows if t['model'] == r['model']]))
```

</details>

### [Beta2.test_stress](../tests/test_beta2.py#L55-L69)

Verify synthetic and injected timing stresses.

Run with `python -m unittest test_beta2.Beta2.test_stress`

<details><summary>Checks</summary>

```python
self.assertEqual(len(synth), 330)
self.assertEqual(Counter((r['shift'] for r in pert)), {'0': 162, '0.14': 162})
self.assertFalse(any((r['decision'] == 'adaptive' for r in pert if r['shift'] == '0.14')))
self.assertEqual(len(audio), 28)
self.assertTrue(any((r['decision'] == 'adaptive' and r['case'] == 'rubato' for r in audio)))
self.assertEqual(r['fixed'], r['adaptive'])
self.assertEqual(r['fixed'], r['adaptive'])
```

</details>

## tests/test_beta3.py · 7 checks

### [Beta3.test_alignment](../tests/test_beta3.py#L20-L24)

Require one-to-one beat matching.

Run with `python -m unittest test_beta3.Beta3.test_alignment`

<details><summary>Checks</summary>

```python
self.assertEqual(f1(self.t, self.t), 1)
self.assertEqual(f1(self.t, self.t[::2]), 2 / 3)
self.assertEqual(f1(self.t, self.t + 0.12), 0)
self.assertEqual(len(pairs([0.02, 0.04], [0.03])[0]), 1)
```

</details>

### [Beta3.test_missing_vote](../tests/test_beta3.py#L26-L31)

Evaluate consensus with a missing engine.

Run with `python -m unittest test_beta3.Beta3.test_missing_vote`

<details><summary>Checks</summary>

```python
self.assertEqual(r['pair'], 'multi+dp')
self.assertEqual(r['confidence'], 'moderate')
self.assertAlmostEqual(r['timing'], 20)
self.assertEqual(fuse(self.t, self.d)['confidence'], 'high')
```

</details>

### [Beta3.test_abstention](../tests/test_beta3.py#L33-L40)

Withhold timing under inadequate support.

Run with `python -m unittest test_beta3.Beta3.test_abstention`

<details><summary>Checks</summary>

```python
self.assertEqual(r['confidence'], 'abstain')
self.assertIsNone(r['timing'])
self.assertRaises(ValueError)
```

</details>

### [Beta3.test_frozen](../tests/test_beta3.py#L42-L45)

Validate the predecessor manifest.

Run with `python -m unittest test_beta3.Beta3.test_frozen`

### [Beta3.test_aggregate](../tests/test_beta3.py#L47-L71)

Rebuild aggregate statistics.

Run with `python -m unittest test_beta3.Beta3.test_aggregate`

<details><summary>Checks</summary>

```python
self.assertEqual(len(evidence), 201)
self.assertEqual(len(table), 9)
self.assertEqual(len(read(OUT / 'contrasts.csv')), 36)
self.assertEqual(len(rows), n)
self.assertTrue(np.allclose(means, [float(m[k]) for m in table]))
self.assertTrue(np.array_equal(rank(means), [int(m[k + '_rank']) for m in table]))
self.assertIn(r['sha'], evidence)
self.assertEqual(b['sha'], r['sha'])
self.assertAlmostEqual(float(b['core2']), float(r['core2']))
self.assertEqual(r['confidence'] == 'abstain', not r['core3_observed'])
self.assertEqual(r['provisional'], r['core2'])
self.assertFalse(r['timing'])
self.assertAlmostEqual(float(r['core3_observed']), float(r['core2']) * (float(r['timing']) / float(b['adaptive'])) ** 0.2)
```

</details>

### [Beta3.test_lab](../tests/test_beta3.py#L73-L82)

Audit ensemble lab outputs.

Run with `python -m unittest test_beta3.Beta3.test_lab`

<details><summary>Checks</summary>

```python
self.assertEqual(Counter((r['group'] for r in lab)), dict(legacy=28, new=48))
self.assertEqual(len(read(OUT / 'stress.csv')), 972)
self.assertEqual(len(read(OUT / 'steps.csv')), 20)
self.assertAlmostEqual(float(r[engine + '_f1']), f1(e[engine], e['truth'], 0.07))
```

</details>

### [Beta3.test_phase](../tests/test_beta3.py#L84-L95)

Expose phase ambiguity.

Run with `python -m unittest test_beta3.Beta3.test_phase`

<details><summary>Checks</summary>

```python
self.assertEqual(phase(self.t, db)[0]['flag'], 'competing')
self.assertEqual(phase(self.t, np.zeros_like(db))[0]['flag'], 'unknown')
self.assertEqual(phase(self.t, db)[0]['flag'], 'supported')
self.assertEqual(len(read(OUT / 'phase.csv')), 76)
self.assertIn(r['flag'], ('supported', 'unknown', 'competing'))
```

</details>

## tests/test_beta4.py · 4 checks

### [Grid.test_missing](../tests/test_beta4.py#L9-L14)

Preserve bar numbering across missing events.

Run with `python -m unittest test_beta4.Grid.test_missing`

<details><summary>Checks</summary>

```python
self.assertEqual(b['anchors'], t[1::4].tolist())
self.assertEqual(b['rotation'], 1)
```

</details>

### [Grid.test_silence](../tests/test_beta4.py#L15-L22)

Avoid inferring bar starts from silence.

Run with `python -m unittest test_beta4.Grid.test_silence`

<details><summary>Checks</summary>

```python
self.assertEqual(d['phase'], 'unknown')
self.assertFalse(b['anchors'])
self.assertRaises(ValueError)
```

</details>

### [Grid.test_rotations](../tests/test_beta4.py#L23-L33)

Check competing meter rotations.

Run with `python -m unittest test_beta4.Grid.test_rotations`

<details><summary>Checks</summary>

```python
self.assertFalse(r['anchors'])
self.assertGreater(r['beat'], 0.96)
self.assertEqual(r['phase'], 'conflict')
self.assertFalse(r['anchors'])
self.assertGreater(r['bar'], 0.9)
```

</details>

### [Grid.test_results](../tests/test_beta4.py#L34-L44)

Reconcile the frozen proposal counts.

Run with `python -m unittest test_beta4.Grid.test_results`

<details><summary>Checks</summary>

```python
self.assertEqual(len(e), 201)
self.assertEqual(len(rows), 162)
self.assertTrue(set(v['downbeats']) <= set(v['beats']))
self.assertAlmostEqual(float(r['delta']), 0.0)
```

</details>

## tests/test_beta4gpu.py · 3 checks

### [TestGPU.test_transport](../tests/test_beta4gpu.py#L10-L27)

Reject incomplete or duplicated simulated transmissions.

Run with `python -m unittest test_beta4gpu.TestGPU.test_transport`

<details><summary>Checks</summary>

```python
self.assertEqual(set(index(events, expected)), expected)
self.assertRaises(ValueError)
self.assertRaises(ValueError)
```

</details>

### [TestGPU.test_frontend](../tests/test_beta4gpu.py#L28-L33)

Check BeatNet feature dimensions and numerical validity.

Run with `python -m unittest test_beta4gpu.TestGPU.test_frontend`

<details><summary>Checks</summary>

```python
self.assertEqual(a.shape[1], 272)
self.assertTrue(np.isfinite(a).all())
self.assertTrue(np.all(a[:, 136:] >= 0))
```

</details>

### [TestGPU.test_disagree](../tests/test_beta4gpu.py#L34-L47)

Preserve score fallback on neural disagreement.

Run with `python -m unittest test_beta4gpu.TestGPU.test_disagree`

<details><summary>Checks</summary>

```python
self.assertEqual(check()['reason'], 'disagreement')
self.assertEqual(check()['delta'], 0)
self.assertEqual(check()['reason'], 'accepted')
```

</details>

## tests/test_expansion.py · 2 checks

### [Expansion.test_design](../tests/test_expansion.py#L6-L23)

Validate prompts, seeds and balance of planned slots.

Run with `python -m unittest test_expansion.Expansion.test_design`

<details><summary>Checks</summary>

```python
self.assertEqual(json.loads((root / 'prompts.json').read_text()), briefs)
self.assertEqual(len({b['lyrics'] for b in briefs}), 18)
self.assertEqual(len(set((j['seed'] for j in jobs))), 486)
self.assertFalse({j['id'] for j in jobs} & {r['track'] for r in old})
self.assertEqual(len(totals), 108)
self.assertEqual(set(totals.values()), {6})
self.assertEqual(list(csv.DictReader(f)), [{k: str(v) for k, v in j.items()} for j in jobs])
self.assertEqual(key(b), j['prompt_sha256'])
```

</details>

### [Expansion.test_checkpoint](../tests/test_expansion.py#L24-L41)

Check resumable generation bookkeeping.

Run with `python -m unittest test_expansion.Expansion.test_checkpoint`

<details><summary>Checks</summary>

```python
self.assertIsNone(restore(f.parent, j))
self.assertEqual(r['flags'], ['duration', 'invalid_audio'])
self.assertEqual(restore(f.parent, j), r)
self.assertRaises(ValueError)
self.assertRaises(ValueError)
```

</details>

## tests/test_pilot.py · 4 checks

### [Pilot.test_baseline](../tests/test_pilot.py#L14-L18)

Pin the 108 historical scorecards and implementation hashes.

Run with `python -m unittest test_pilot.Pilot.test_baseline`

<details><summary>Checks</summary>

```python
self.assertEqual(sum((k.startswith('scorecards/') for k in manifest)), 108)
self.assertEqual(digest(ROOT / path), expected, path)
```

</details>

### [Pilot.test_inventory](../tests/test_pilot.py#L20-L44)

Exercise the 54-slot intake with malformed, missing and duplicate media.

Run with `python -m unittest test_pilot.Pilot.test_inventory`

<details><summary>Checks</summary>

```python
self.assertEqual(len(set(paths)), 54)
self.assertFalse(issues)
self.assertEqual(sum((r['status'] == 'decoded' for r in rows)), 54)
self.assertEqual(len(issues), 4)
self.assertEqual(rows[2]['status'], 'invalid')
self.assertEqual(rows[3]['status'], 'missing')
self.assertEqual(rows[4]['duration_sec'], 1)
self.assertEqual(rows[0]['sha256'], rows[1]['sha256'])
```

</details>

### [Pilot.test_whole_beat](../tests/test_pilot.py#L46-L51)

Measure whole-beat ambiguity after silence.

Run with `python -m unittest test_pilot.Pilot.test_whole_beat`

<details><summary>Checks</summary>

```python
self.assertAlmostEqual(return_error_ms(k * 0.5 + 0.07 + (k >= 192) * shift, k, 120, 192), shift * 1000)
self.assertRaises(ValueError)
```

</details>

### [Pilot.test_audio_return](../tests/test_pilot.py#L53-L65)

Compare an audible return with its expected clock.

Run with `python -m unittest test_pilot.Pilot.test_audio_return`

<details><summary>Checks</summary>

```python
self.assertAlmostEqual(return_error_ms(peaks, indices, 120.0, 192), delay * 1000, delta=1)
```

</details>
