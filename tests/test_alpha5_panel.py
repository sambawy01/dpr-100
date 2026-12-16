import json
from pathlib import Path
from statistics import mean
import unittest
from alpha4.audit import read
from alpha4.report import DOMAINS

OUT=Path('alpha5/results')


class Panel5(unittest.TestCase):
    def test_inputs(self):
        evidence=json.loads((OUT/'evidence.json').read_text())
        inventory=json.loads(Path('pilot/v23-162.json').read_text())
        self.assertEqual({r['id']:r['sha256'] for r in inventory},
                         {k:v['sha'] for k,v in evidence.items()})
        tracks=read(OUT/'tracks.csv')
        self.assertEqual(len(tracks),162)
        self.assertEqual(set(evidence),{r['track'] for r in tracks})
        prev={r['track']:r for r in read(Path('alpha4/results/tracks.csv'))}
        for row in tracks:
            key=row['track']
            d=evidence[key]
            self.assertAlmostEqual(float(row['core5']),sum(float(row[k]) for k in DOMAINS))
            self.assertAlmostEqual(float(row['c5']),float(prev[key]['c4']))
            for k in DOMAINS:
                original=d if k in ('performance','harmony') else prev[key]
                self.assertAlmostEqual(float(row[k]),float(original[k]))
            self.assertGreaterEqual(d['windows'],30)

    def test_ranks(self):
        tracks=read(OUT/'tracks.csv')
        table=read(OUT/'comparison.csv')
        self.assertEqual(len(table),9)
        for model in table:
            selected=[r for r in tracks if r['model']==model['model']]
            self.assertEqual(len(selected),18)
            for k in ('core4','core5','c5','no_harmony','no_continuity'):
                y=mean(float(r[k]) for r in selected)
                self.assertAlmostEqual(y,float(model[k]))
                self.assertEqual(int(model[k+'_rank']),1+sum(round(float(r[k]),2)>round(y,2) for r in table))

    def test_replay(self):
        cases=read(OUT/'neutrality.csv')
        self.assertEqual(len(cases),45)
        prev=Path('alpha4/results')
        reference={('root'+r['root'],r['case']):float(r['delta']) for r in read(prev/'neutrality.csv')}
        reference.update({('lead'+r['lead_hz']+'_5',r['depth_cents']):float(r['delta'])
                          for r in read(prev/'vibrato.csv') if r['depth_cents']!='0'})
        self.assertEqual(len(reference),33)
        for row in cases:
            key=(row['group'],row['case'])
            if key in reference:
                self.assertAlmostEqual(float(row['old_delta']),reference.pop(key),delta=.01)
            self.assertEqual(int(row['within']),int(abs(float(row['delta']))<=2))
        self.assertFalse(reference)
        self.assertEqual(len(read(OUT/'overlay.csv')),162)
        self.assertEqual(len(read(OUT/'challenge.csv')),648)
