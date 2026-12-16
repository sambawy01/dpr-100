"""Reconcile the released tables without audio, learned models or private caches."""
import json
import statistics
import unittest
from pathlib import Path

from alpha4.audit import read
from alpha4.report import common, DOMAINS, CAPS, BUDGET

OUT=Path('alpha4/results')


class Alpha4Panel(unittest.TestCase):
    def test_reproduction(self):
        tracks=read(OUT/'tracks.csv')
        old={r['track']:r for r in read(Path('alpha3/results/tracks.csv'))}
        inventory=json.loads(Path('pilot/v23-162.json').read_text())
        evidence=json.loads((OUT/'evidence.json').read_text())
        self.assertEqual(len(tracks),162)
        self.assertEqual(set(old),{r['track'] for r in tracks})
        self.assertEqual({r['id']:r['sha256'] for r in inventory},
                         {k:v['sha'] for k,v in evidence.items()})
        for row in tracks:
            prev=old[row['track']]
            self.assertAlmostEqual(float(prev['alpha3']),float(row['core3']))
            self.assertAlmostEqual(float(prev['dpr_c']),float(row['c3']))
            self.assertAlmostEqual(common(prev),float(row['matched3']))
            self.assertAlmostEqual(sum(float(row[k]) for k in DOMAINS),float(row['core4']))
            self.assertAlmostEqual(sum(float(row[k]) for k in CAPS)*100/BUDGET,float(row['c4']))
            for k in ('mix','signal','editing','tempo','meter','style','duration'):
                self.assertAlmostEqual(float(prev[k]),float(row[k]))
            self.assertLessEqual(float(row['arrangement']),11)
            self.assertLessEqual(float(row['vocal']),3)

    def test_matched(self):
        controls=read(OUT/'cross_brief.csv')
        self.assertEqual(len(controls),972)
        for row in read(OUT/'tracks.csv'):
            group=[c for c in controls if c['track']==row['track']]
            self.assertEqual(len(group),6)
            match,=[g for g in group if int(g['matched'])]
            self.assertEqual(match['test_brief'],row['brief'])
            self.assertAlmostEqual(float(match['c4']),float(row['c4']))

    def test_order(self):
        tracks=read(OUT/'tracks.csv')
        table=read(OUT/'comparison.csv')
        self.assertEqual(len(table),9)
        for k in ('core3','core4','c3','matched3','c4'):
            means={}
            for r in table:
                vals=[float(t[k]) for t in tracks if t['model']==r['model']]
                self.assertEqual(len(vals),18)
                means[r['model']]=statistics.mean(vals)
                self.assertAlmostEqual(float(r[k]),means[r['model']],delta=.00051)
            for r in table:
                place=1+sum(round(x,2)>round(means[r['model']],2) for x in means.values())
                self.assertEqual(place,int(r[k+'_rank']))
