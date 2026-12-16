import unittest
import numpy as np
from alpha7.continuity import continuity, MS
from alpha7.pitch import pitch
from alpha5.detect import SR
from alpha7.modulation import pitch_control


class Signal7(unittest.TestCase):
    def test_tremolo(self):
        t=np.arange(4*SR)/SR
        x=np.sin(2*np.pi*t*471)
        dry=np.column_stack([x,x]).astype('f')
        wet=dry*(.6+.4*np.sin(2*np.pi*6*t))[:,None]
        self.assertGreater(pitch(wet)['windows'],30)
        self.assertAlmostEqual(pitch(dry)['harmony'],pitch(wet)['harmony'],delta=.1)

    def test_motion(self):
        rows=list(pitch_control())
        for d in [0,.4]:
            points=[x['harmony'] for x in rows if x['shape']=='jitter' and x['am']==d]
            self.assertTrue(np.all(np.diff(points)<0))
            self.assertGreater(points[0]-points[-1],5)
        self.assertTrue(all(r['harmony']>14 for r in rows if r['shape']!='jitter'))

    def test_periodic_damage(self):
        a=np.random.default_rng(92).normal(size=(6*SR,2)).astype('f')*.1
        for t in range(1,5):
            a[t*SR:t*SR+20*MS]=0
        events=continuity(a,[])['events']
        self.assertEqual(sum(e['train'] and e['units']>0 and e['digital'] for e in events),4)

    def test_repeated_loop(self):
        a=np.random.default_rng(391).normal(size=(SR,2)).astype('f')*.1
        a[SR//2:SR//2+20*MS]=0
        x=np.tile(a,(6,1))
        events=continuity(x,[])['events']
        self.assertEqual(sum(e['echo'] and e['units']==0 for e in events),6)

    def test_unilateral(self):
        a=np.random.default_rng(505).normal(size=(4*SR,2)).astype('f')*.1
        a[SR:SR+20*MS,0]=0
        for x,channel in [(a,'L'),(a[:,::-1],'R')]:
            events=continuity(x,[])['events']
            self.assertEqual(len(events),1)
            self.assertEqual(events[0]['channel'],channel)
            self.assertEqual(events[0]['units'],.5)

    def test_invalid(self):
        x=np.zeros((4*SR,2))
        with self.assertRaises(ValueError):
            continuity(x,[])
        with self.assertRaises(ValueError):
            pitch(x)

    def test_smooth_cycles(self):
        t=np.arange(8*SR)/SR
        dry=np.random.default_rng(130).normal(size=(len(t),2))*.1
        wet=dry*(.5-.5*np.cos(2*np.pi*5*t))[:,None]
        result=continuity(wet.astype('f'),[])
        self.assertGreater(sum(e['fade'] for e in result['events']),8)
        self.assertGreater(result['performance'],9.5)
