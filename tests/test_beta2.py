from collections import Counter
from pathlib import Path
import json
import unittest
import numpy as np
from alpha4.audit import read
from beta2.adaptive import score
from beta2.lab import trial, cases
from beta2.replay import verify


class Beta2(unittest.TestCase):
    def test_freeze(self):
        for line in Path('beta2/baseline.sha256').read_text().splitlines():
            sha,path=line.split(maxsplit=1)
            verify(Path(path),sha)

    def test_sequence(self):
        with self.assertRaises(ValueError):
            score([1]*60,{})
        with self.assertRaises(ValueError):
            score([1,np.nan],{})
        data=dict(cases(192,120,11))
        for k in ('fixed','groove','gap','step','gap_step','ramp_step'):
            a=trial(data[k])
            self.assertEqual(a['fixed'],a['adaptive'])
        for k in ('ramp','rubato'):
            a=trial(data[k])
            self.assertGreater(a['adaptive'],a['fixed'])
            self.assertLess(a['adaptive'],a['local'])

    def test_replay(self):
        rows=read(Path('beta2/results/tracks.csv'))
        refs=read(Path('beta2/results/references.csv'))
        self.assertEqual((len(rows),len(refs)),(162,39))
        evidence=json.loads(Path('beta2/results/evidence.json').read_text())
        self.assertEqual(set(evidence),{r['sha'] for r in rows+refs})
        for r in rows+refs:
            v=evidence[r['sha']]
            s=score(v['times'],v['clock'])
            self.assertEqual(r['decision'],s['decision'])
            self.assertAlmostEqual(float(r['adaptive']),s['adaptive'])
            self.assertGreaterEqual(s['adaptive'],s['fixed'])
            self.assertLessEqual(s['adaptive'],20)
        old=read(Path('beta1/results/tracks.csv'))
        for r,t in zip(rows,old,strict=True):
            self.assertEqual(r['track'],t['track'])
            self.assertAlmostEqual(float(r['core1']),float(t['core']))
            self.assertAlmostEqual(float(r['ref1']),float(t['relative']))
        self.assertEqual(len(read(Path('beta2/results/contrasts.csv'))),36)
        for r in read(Path('beta2/results/comparison.csv')):
            for k in ['core1','core2','ref1','ref2']:
                self.assertAlmostEqual(float(r[k]),np.mean([float(t[k]) for t in rows if t['model']==r['model']]))

    def test_stress(self):
        synth=read(Path('beta2/results/synthetic.csv'))
        self.assertEqual(len(synth),330)
        for r in synth:
            if r['case'] not in ('ramp','rubato'):
                self.assertEqual(r['fixed'],r['adaptive'])
        pert=read(Path('beta2/results/perturbed.csv'))
        self.assertEqual(Counter(r['shift'] for r in pert),{'0':162,'0.14':162})
        self.assertFalse(any(r['decision']=='adaptive' for r in pert if r['shift']=='0.14'))
        audio=read(Path('beta2/results/audio.csv'))
        self.assertEqual(len(audio),28)
        for r in audio:
            if r['case'] not in ('ramp','rubato'):
                self.assertEqual(r['fixed'],r['adaptive'])
        self.assertTrue(any(r['decision']=='adaptive' and r['case']=='rubato' for r in audio))
