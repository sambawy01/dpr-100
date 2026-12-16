import unittest,json
from pathlib import Path
import numpy as np
from beta4.grid import resolve,bars
from beta4.stress import trials
from alpha4.audit import read

class Grid(unittest.TestCase):
    def test_missing(self):
        t=np.arange(60)*.5+.2
        beats=np.delete(t,[6,15,19])
        b=bars(beats,np.zeros(4000),t[1::4])
        self.assertEqual(b['anchors'],t[1::4].tolist())
        self.assertEqual(b['rotation'],1)
    def test_silence(self):
        t=np.arange(80)*.5
        z=np.zeros(4200)
        pred,d,b=resolve(t,z,z,[])
        self.assertEqual(d['phase'],'unknown')
        self.assertFalse(b['anchors'])
        with self.assertRaises(ValueError):
            resolve(t[::-1],z,z,[])
    def test_rotations(self):
        for r in trials():
            if r['case']=='even':
                self.assertFalse(r['anchors'])
            if r['case'] in ['pickup','offbass','dominant_offbass','wrong_phase']:
                self.assertGreater(r['beat'],.96)
                if r['case']=='dominant_offbass':
                    self.assertEqual(r['phase'],'conflict')
                    self.assertFalse(r['anchors'])
                else:
                    self.assertGreater(r['bar'],.90)
    def test_results(self):
        folder=Path('beta4/results')
        e=json.loads((folder/'events.json').read_text())
        self.assertEqual(len(e),201)
        rows=read(folder/'tracks.csv')
        self.assertEqual(len(rows),162)
        for r in rows+read(folder/'references.csv'):
            v=e[r['sha']]
            self.assertTrue(set(v['downbeats'])<=set(v['beats']))
            if r['fallback']=='1' or r['phase']!='shifted':
                self.assertAlmostEqual(float(r['delta']),0.)
