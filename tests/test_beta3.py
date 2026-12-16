from collections import Counter
from pathlib import Path
import json, unittest
import numpy as np
from alpha.report import rank
from alpha4.audit import read
from alpha2.separate import verify
from beta3.ensemble import pairs, f1, fuse

OUT=Path('beta3/results')


class Beta3(unittest.TestCase):
    def setUp(self):
        self.t=np.arange(.25,48,.5)
        v=np.zeros(4801)
        v[25::50]=2
        self.d=dict(multi=self.t,dp=self.t,seconds=48,flux=v)

    def test_alignment(self):
        self.assertEqual(f1(self.t,self.t),1)
        self.assertEqual(f1(self.t,self.t[::2]),2/3)
        self.assertEqual(f1(self.t,self.t+.12),0)
        self.assertEqual(len(pairs([.02,.04],[.03])[0]),1)

    def test_missing_vote(self):
        r=fuse([],self.d)
        self.assertEqual(r['pair'],'multi+dp')
        self.assertEqual(r['confidence'],'moderate')
        self.assertAlmostEqual(r['timing'],20)
        self.assertEqual(fuse(self.t,self.d)['confidence'],'high')

    def test_abstention(self):
        for d in [dict(self.d,flux=np.ones(4801)),dict(self.d,dp=self.t-.15,multi=self.t+.15),
                  dict(self.d,dp=[],multi=[])]:
            r=fuse(self.t,d)
            self.assertEqual(r['confidence'],'abstain')
            self.assertIsNone(r['timing'])
        with self.assertRaises(ValueError):
            fuse([.2,.1],self.d)

    def test_frozen(self):
        for line in Path('beta3/baseline.sha256').read_text().splitlines():
            sha,path=line.split(maxsplit=1)
            verify(Path(path),sha)

    def test_aggregate(self):
        evidence=json.loads((OUT/'events.json').read_text())
        self.assertEqual(len(evidence),201)
        for name,n in [('tracks.csv',162),('references.csv',39)]:
            rows=read(OUT/name)
            self.assertEqual(len(rows),n)
            for r,b in zip(rows,read(Path('beta2/results')/name),strict=True):
                self.assertIn(r['sha'],evidence)
                self.assertEqual(b['sha'],r['sha'])
                self.assertAlmostEqual(float(b['core2']),float(r['core2']))
                self.assertEqual(r['confidence']=='abstain',not r['core3_observed'])
                if r['confidence']=='abstain':
                    self.assertEqual(r['provisional'],r['core2'])
                    self.assertFalse(r['timing'])
                else:
                    self.assertAlmostEqual(float(r['core3_observed']),float(r['core2'])*
                        (float(r['timing'])/float(b['adaptive']))**.2)
        rows=read(OUT/'tracks.csv')
        table=read(OUT/'comparison.csv')
        self.assertEqual(len(table),9)
        self.assertEqual(len(read(OUT/'contrasts.csv')),36)
        for k in ['core2','provisional','ref2','ref3']:
            means=np.array([np.mean([float(r[k]) for r in rows if r['model']==m['model']]) for m in table])
            self.assertTrue(np.allclose(means,[float(m[k]) for m in table]))
            self.assertTrue(np.array_equal(rank(means),[int(m[k+'_rank']) for m in table]))

    def test_lab(self):
        lab=read(OUT/'lab.csv')
        events=json.loads((OUT/'lab_events.json').read_text())
        self.assertEqual(Counter(r['group'] for r in lab),dict(legacy=28,new=48))
        for r in lab:
            e=events[r['sha']]
            for engine in ['neural','multi','dp','consensus']:
                self.assertAlmostEqual(float(r[engine+'_f1']),f1(e[engine],e['truth'],.07))
        self.assertEqual(len(read(OUT/'stress.csv')),972)
        self.assertEqual(len(read(OUT/'steps.csv')),20)

    def test_phase(self):
        from beta3.phase import phase
        db=np.zeros(4801)
        db[50::50]=10
        self.assertEqual(phase(self.t,db)[0]['flag'],'competing')
        self.assertEqual(phase(self.t,np.zeros_like(db))[0]['flag'],'unknown')
        db[:]=0
        db[25::50]=10
        self.assertEqual(phase(self.t,db)[0]['flag'],'supported')
        for r in read(OUT/'phase.csv'):
            self.assertIn(r['flag'],('supported','unknown','competing'))
        self.assertEqual(len(read(OUT/'phase.csv')),76)
