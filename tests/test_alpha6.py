import unittest
import numpy as np
from alpha6.core import core, continuity, DOMAINS, SR
from alpha6.challenge import sweep


class Alpha6(unittest.TestCase):
    def test_scale(self):
        for fraction in (0,.1,.5,.9,1):
            self.assertAlmostEqual(core({k:fraction*v for k,v in DOMAINS.items()}),100*fraction)
        self.assertLess(core(dict(DOMAINS,mix=0)),88)
        self.assertAlmostEqual(core(dict(DOMAINS,mix=0),1),88)
        with self.assertRaises(ValueError):
            core(dict(DOMAINS,mix=20))

    def test_gradation(self):
        series=[r['score'] for r in sweep() if not r['periodic']]
        self.assertTrue(np.all(np.diff(series)<=0))
        self.assertGreater(len(set(series)),5)
        self.assertGreater(series[4],series[8])

    def test_rhythmic(self):
        self.assertTrue(all(x['score']==10 for x in sweep() if x['periodic']))

    def test_event(self):
        x=np.random.default_rng(600).standard_normal((4*SR,2))*.08
        x[SR:SR+SR//50]=0
        for y in (x,x[:,::-1],.05*x):
            result=continuity(y,[1000])
            self.assertEqual(len(result['events']),1)
            self.assertFalse(result['narrow'])
            self.assertAlmostEqual(result['units_per_minute'],15)
            self.assertAlmostEqual(result['events'][0]['ms'],1000,delta=3)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            continuity(np.zeros((3*SR,2)),[])
        with self.assertRaises(ValueError):
            continuity(np.zeros(SR),[])
