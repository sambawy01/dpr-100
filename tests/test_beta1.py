import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
from beta1.blind import design
from beta1.validate import audit, analyze, reliability
from beta1.report import compare, bootstrap
from alpha.report import write_csv
from alpha4.audit import read


class Beta(unittest.TestCase):
    def setUp(self):
        self.tracks={r['track']:float(r['core7']) for r in read(Path('alpha7/results/tracks.csv'))}

    def test_design(self):
        key=list(design(self.tracks))
        audit(key,set(self.tracks))
        key[-1]['code']=key[0]['code']
        with self.assertRaises(ValueError):
            audit(key,set(self.tracks))

    def test_blind_pipeline(self):
        key=list(design(self.tracks))
        with TemporaryDirectory() as tmp:
            out=Path(tmp)
            write_csv(out/'PRIVATE.csv',key)
            for panel in {r['panel'] for r in key}:
                folder=out/panel
                folder.mkdir()
                rows=[]
                for r in key:
                    if r['panel']==panel:
                        n=min(5,1+int(self.tracks[r['track']]/20))
                        rows.append(dict(code=r['code'],order=r['order'],ready=n,
                                         repair_seconds=5-n,unfinished=0,recognized=0))
                write_csv(folder/'ratings.csv',rows)
            stats=analyze(out,self.tracks)
            self.assertEqual(stats['interval_alpha'],1)
            self.assertEqual(stats['repeat_mae'],0)
            self.assertGreater(stats['readiness_rho'],0)
            rows[-1].update(ready='',repair_seconds='',unfinished='',recognized='')
            write_csv(folder/'ratings.csv',rows)
            self.assertEqual(analyze(out,self.tracks)['status'],'pending')
            rows[-1].update(ready=6,repair_seconds=5,unfinished=0,recognized=0)
            write_csv(folder/'ratings.csv',rows)
            with self.assertRaises(ValueError):
                analyze(out,self.tracks)
        self.assertIsNone(reliability(np.ones((162,3))))

    def test_reference(self):
        x=np.ones((9,6,3))
        a=compare(x,np.array([1.,2.]))
        b=compare(x,np.zeros(4))
        self.assertEqual((a.mean()+b.mean())/2,62.5)
        boot=bootstrap([a,b],101)
        self.assertEqual(boot.shape,(101,9))
        self.assertTrue((np.ptp(boot,axis=1)==0).all())
        self.assertTrue(np.array_equal(boot,bootstrap([a,b],101)))

    def test_committed(self):
        folder=Path('beta1/results')
        refs=read(folder/'references.csv')
        self.assertEqual(len({r['sha256'] for r in refs}),39)
        self.assertEqual(len(read(folder/'contrasts.csv')),36)
        rows=read(folder/'tracks.csv')
        self.assertEqual({r['track']:float(r['core']) for r in rows},self.tracks)
        for r in rows:
            a,b=[np.mean([100*(float(r['core'])>float(d['core']))+
                          50*(float(r['core'])==float(d['core'])) for d in refs if d['artist']==artist])
                 for artist in sorted({d['artist'] for d in refs})]
            self.assertAlmostEqual((a+b)/2,float(r['relative']))
        results=read(folder/'comparison.csv')
        for r in results:
            self.assertAlmostEqual(float(r['relative']),np.mean([float(t['relative']) for t in rows
                                                              if t['model']==r['model']]))
