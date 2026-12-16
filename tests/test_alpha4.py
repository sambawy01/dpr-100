import csv
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np

from alpha4.report import common, frozen, BUDGET, DOMAINS, CAPS, summary
from alpha4.lab import defects, CASES, MARGIN, fixture
from alpha4.extract import direct, spectrum
from alpha2.separate import SR


class Alpha4(unittest.TestCase):
    def test_baseline(self):
        frozen()
        self.assertEqual(BUDGET,94)
        self.assertEqual(sum(DOMAINS.values()),100)

    def test_control_coverage(self):
        row=dict(CAPS,ordered_cues=1,percussion_dip=1,voice_match=1)
        self.assertEqual(common(row),100)
        self.assertEqual(common(dict(row,vocal=0,arrangement=0)),100)
        self.assertLess(common(dict(row,voice_match=0)),100)

    def test_missing_data(self):
        with self.assertRaises(ValueError):
            summary([],None)
        with self.assertRaises(ValueError):
            direct(np.zeros((900,560)),dict(beat_times=[],downbeat_times=[]),20)

    def test_no_source_network(self):
        a=fixture(400,'loop')
        t=np.arange(0,48,.5)
        with patch('alpha2.separate.net',side_effect=AssertionError):
            raw=direct(spectrum(a),dict(beat_times=t,downbeat_times=t[::4]),len(a)/SR)
        self.assertEqual(raw['voice'],raw['band'])
        self.assertLess(abs(raw['clock']['bpm']-120),.1)

    def test_defect_dose(self):
        rows=list(defects())
        self.assertEqual(len(rows),36)
        for name in {d[0] for d in rows}:
            group=[r for r in rows if r[0]==name]
            self.assertEqual(len(group),6)
            y=[r[-1] for r in group]
            self.assertTrue(np.isfinite(y).all())
            self.assertGreater(y[-1],y[0])
            if name in ('impulses','dc_linear'):
                np.testing.assert_allclose(y,[r[1] for r in group],atol=1e-6)

    def test_neutrality_accounting(self):
        with Path('alpha4/results/neutrality.csv').open() as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),27)
        self.assertEqual({(int(r['root']),r['case']) for r in rows},
                         {(hz,c) for hz in [352,400,440] for c in CASES[1:]})
        for r in rows:
            self.assertAlmostEqual(float(r['variant'])-float(r['baseline']),float(r['delta']))
            self.assertEqual(int(r['within']),abs(float(r['delta']))<=MARGIN)
