import unittest
import numpy as np
from alpha5.detect import measure, SR, pitch, gaps
from alpha5.lab import stereo
from alpha5.report import report


class Detectors(unittest.TestCase):
    def test_ineligible(self):
        for a in [np.zeros((4*SR,2)),np.ones((SR,2)),np.ones(SR),np.full((4*SR,2),np.nan)]:
            with self.assertRaises(ValueError):
                measure(a)
        with self.assertRaises(ValueError):
            report([],None)

    def test_vibrato_and_jitter(self):
        t=np.arange(SR*6)/SR
        rng=np.random.default_rng(973)
        jitter=np.interp(t,np.arange(0,7,.025),rng.normal(size=280))
        def points(curve):
            phase=np.cumsum(580*2**(curve/1200))*2*np.pi/SR
            return pitch(stereo(.2*np.sin(phase)))['harmony']
        smooth=points(45*np.sin(2*np.pi*6*t))
        self.assertGreater(smooth,14)
        self.assertLess(points(40*jitter),smooth-2)

    def test_gaps(self):
        t=np.arange(4*SR)/SR
        for ratio in (0,.5,2):
            for duration in (0,10,20,50):
                x=np.sin(2*np.pi*440*t)
                x[SR:SR+duration*12]=0
                out=gaps(stereo(x+ratio*np.sin(2*np.pi*660*t)))
                events=out['hard_ms']+out['band_ms']
                self.assertEqual(len(events),int(duration>0))
                if duration:
                    self.assertLessEqual(abs(events[0]-1000),12)

    def test_channel_swap(self):
        t=np.arange(4*SR)/SR
        a=np.column_stack([np.sin(2*np.pi*f*t) for f in (410,640)])
        self.assertEqual(measure(a),measure(a[:,::-1]))
