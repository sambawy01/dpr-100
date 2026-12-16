import json
import math
import statistics
import unittest
from pathlib import Path
from alpha4.audit import read
from alpha6.core import DOMAINS, repeated

OUT=Path('alpha6/results')


class Alpha6Panel(unittest.TestCase):
    def test_interleaved(self):
        events=[100,320,1101,1600,2102,3101]
        self.assertEqual(repeated(events),{0,2,4,5})

    def test_rebuild(self):
        prev={r['track']:r for r in read(Path('alpha5/results/tracks.csv'))}
        rows=read(OUT/'tracks.csv')
        evidence=json.loads((OUT/'evidence.json').read_text())
        self.assertEqual(len(rows),162)
        self.assertEqual({r['track'] for r in rows},set(prev))
        self.assertEqual(set(evidence),set(prev))
        for row in rows:
            key=row['track']
            self.assertAlmostEqual(float(row['core5']),float(prev[key]['core5']))
            self.assertAlmostEqual(float(row['c6']),float(prev[key]['c5']))
            self.assertAlmostEqual(float(row['performance']),evidence[key]['performance'])
            y=100*math.exp(sum(w*math.log(float(row[k])/w)/100 for k,w in DOMAINS.items()))
            self.assertAlmostEqual(y,float(row['core6']))
            self.assertLessEqual(y,float(row['additive6'])+1e-9)
            self.assertLessEqual(float(row['delivered5']),float(row['core5'])+1e-9)

    def test_ranking(self):
        tracks=read(OUT/'tracks.csv')
        table=read(OUT/'comparison.csv')
        self.assertEqual(len(table),9)
        for model in table:
            rows=[r for r in tracks if r['model']==model['model']]
            self.assertEqual(len(rows),18)
            for k in ('core5','delivered5','additive6','core6','geo_prepared','c6'):
                mean=statistics.mean(float(r[k]) for r in rows)
                self.assertAlmostEqual(float(model[k]),mean)
                self.assertEqual(int(model[k+'_rank']),1+sum(
                    round(float(r[k]),2)>round(mean,2) for r in table))

    def test_experiments(self):
        rows=read(OUT/'neutrality.csv')
        self.assertEqual(len(rows),80)
        for r in rows:
            if r['status']=='scored':
                self.assertEqual(int(r['within']),int(abs(float(r['delta']))<=2))
            else:
                self.assertFalse(r['within'])
        self.assertEqual(len(read(OUT/'challenge.csv')),3240)
        self.assertEqual(len(read(OUT/'contrasts.csv')),36)
        self.assertEqual(len(read(OUT/'omit.csv')),63)
        self.assertEqual(len(read(OUT/'attenuation.csv')),30)
