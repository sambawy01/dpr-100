import unittest
import numpy as np
from alpha.rhythm import timing, form
from alpha.features import tonal, RATE
from alpha.score import arrangement, q, WEIGHTS
from alpha.report import rank, resample


class TestAlpha(unittest.TestCase):
    def test_grid_return(self):
        def beats(delay):
            # 150 s clock with an eight-bar drum break. 20 ms neural frames.
            n = 7500
            indices = np.r_[0:160,192:300]
            loc = 2+25*indices+delay*(indices>=192)
            mel = np.zeros((n,128),dtype='f')
            logits = np.full((2,n),-5.)
            logits[0,loc] = 6
            logits[1,loc[::4]] = 6
            mel[loc] = 1
            return timing(logits,mel)
        self.assertLess(beats(0)['phase_jump'],1.)
        for frames in [3,6,12]:
            r=beats(frames)
            self.assertAlmostEqual(r['phase_jump'],frames*20,delta=1)
            self.assertLess(r['grid30'],.7)

    def test_static_music(self):
        # Simulated identical four-bar phrases with high within-phrase activity.
        template=np.random.default_rng(43).uniform(0,8,(400,128)).astype('f')
        for mel in [np.ones((8000,128)),np.tile(template,(20,1))]:
            r=form(mel,np.ones((320,12)),120)
            self.assertEqual(arrangement(dict(r,duration=160,active_ratio=1,
                                             end_db=-60,end_sample=0)),0)

    def test_shift(self):
        t=np.arange(10*RATE)/RATE
        for cents in [-30,0,20]:
            x=sum(np.sin(2*np.pi*f*2**(cents/1200)*t) for f in [220,329.628,440])
            ch,stats=tonal(x.astype('f'))
            self.assertAlmostEqual(stats['tuning_cents'],cents,delta=2)

    def test_rules(self):
        self.assertEqual(sum(WEIGHTS.values()),100)
        self.assertEqual(q(40,10,30),.5)
        self.assertEqual(rank(np.array([54.357,61,54.356])).tolist(),[2,1,2])
        samples=resample(np.tile(np.arange(6)[None,:,None],(9,1,3)),100)
        self.assertTrue(np.all(samples==samples[:,0:1]))
