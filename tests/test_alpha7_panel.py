"""Independent checks of the committed Alpha 7 report."""
import json
import math
import statistics
import unittest
from pathlib import Path
from alpha4.audit import read
from alpha4.report import DOMAINS
from alpha2.separate import verify
from alpha7.lab import unaffected

OUT=Path('alpha7/results')


class Alpha7Panel(unittest.TestCase):
    def test_baseline(self):
        for line in Path('alpha7/baseline.sha256').read_text().splitlines():
            sha,path=line.split(maxsplit=1)
            verify(Path(path),sha)
        prev={r['track']:r for r in read(Path('alpha6/results/tracks.csv'))}
        evidence=json.loads((OUT/'evidence.json').read_text())
        inv=json.loads(Path('pilot/v23-162.json').read_text())
        self.assertEqual({d['id']:d['sha256'] for d in inv},{k:v['sha'] for k,v in evidence.items()})
        rows=read(OUT/'tracks.csv')
        self.assertEqual(len(rows),162)
        self.assertEqual(set(prev),{r['track'] for r in rows})
        for r in rows:
            old=prev[r['track']]
            self.assertAlmostEqual(float(r['core6']),float(old['core6']))
            self.assertAlmostEqual(float(r['c7']),float(old['c6']))
            for k in set(DOMAINS)-{'performance','harmony'}:
                self.assertAlmostEqual(float(old[k]),float(r[k]))
            v=evidence[r['track']]
            self.assertGreaterEqual(v['windows'],30)
            d=v['continuity']
            mass=sum(e['units'] for e in d['events'])+len(d['narrow'])/2
            self.assertAlmostEqual(float(r['performance']),10/(1+mass*10/v['seconds']))
            total=sum(w*math.log(float(r[k])/w) for k,w in DOMAINS.items())/100
            self.assertAlmostEqual(float(r['core7']),100*math.exp(total))

    def test_order(self):
        tracks=read(OUT/'tracks.csv')
        table=read(OUT/'comparison.csv')
        self.assertEqual(len(table),9)
        for model in table:
            panel=[r for r in tracks if r['model']==model['model']]
            self.assertEqual(len(panel),18)
            for k in ['core6','core7','c7','pitch_only','gaps_only','no_continuity','no_pitch']:
                mean=statistics.mean(float(r[k]) for r in panel)
                self.assertAlmostEqual(float(model[k]),mean)
                self.assertEqual(int(model[k+'_rank']),1+sum(
                    round(float(r[k]),2)>round(mean,2) for r in table))

    def test_lab_equations(self):
        # The lab's five unaffected pillars match the deployed as-delivered ones.
        raw=json.loads(Path('alpha2/results/measurements.json').read_text())
        direct=json.loads(Path('alpha4/results/evidence.json').read_text())
        for r in read(OUT/'tracks.csv'):
            k=r['track']
            for name,value in unaffected({**raw[k],**direct[k]['raw']}).items():
                self.assertAlmostEqual(value,float(r[name]))

    def test_challenges(self):
        challenge=read(OUT/'challenge.csv')
        self.assertEqual(len(challenge),4536)
        for row in read(OUT/'localization.csv'):
            items=[r for r in challenge if r['block']==row['block'] and r['depth']==row['depth']]
            self.assertEqual(len(items),648)
            for k in ['a6','a7','a6_charged','a7_charged','original_a7']:
                self.assertEqual(sum(int(r[k]) for r in items),int(row[k]))
        self.assertEqual(len(read(OUT/'tremolo.csv')),162)
        self.assertEqual(len(read(OUT/'codec.csv')),648)
        self.assertEqual(len(read(OUT/'pitch.csv')),36)
        rows=read(OUT/'neutrality.csv')
        self.assertEqual(len(rows),88)
        for r in rows:
            if r['score']:
                self.assertEqual(int(r['within']),abs(float(r['delta']))<=2)
            if r['case']=='tremolo':
                self.assertEqual(r['within'],'1')

    def test_deep_and_periodic(self):
        rows=read(OUT/'neutrality.csv')
        deep=[v for v in rows if v['case']=='deep']
        self.assertEqual(len(deep),2)
        self.assertTrue(all(row['within']=='1' for row in deep))
        series=read(OUT/'envelopes.csv')
        self.assertEqual(len(series),32)
        for r in series:
            if r['case'].endswith('mute'):
                self.assertEqual(r['targets'],r['matches'])
            else:
                self.assertGreaterEqual(float(r['continuity']),8)
        fixed=next(r for r in read(OUT/'localization.csv') if r['block']=='fixed')
        self.assertGreater(int(fixed['a7_charged']),.95*int(fixed['n']))
