import unittest
import numpy as np
from alpha2.clock import analyze
from alpha2.extract import faults,cuts
from alpha2.sources import instability,interruptions,translation
from alpha2.separate import DT,N,SR,HOP
from alpha2.score import scores,structure,continuity,WEIGHTS
from scipy.fft import rfft


def timeline(ms=0,groove=False,skip=False):
    beats=np.r_[0:160,192:300]
    times=beats*.5+ms/1000*(beats>=192)
    if groove:
        times+=np.array([0,.034,-.005,.034])[beats%4]
    down=times[::4]
    if skip:
        times=np.delete(times,80)
    flux=np.zeros(int(151/DT))
    flux[np.rint(times/DT).astype(int)]=1
    return analyze(times,down,flux,151)


class Alpha2(unittest.TestCase):
    def test_break(self):
        base=timeline()
        self.assertTrue(base['pulse_support'])
        self.assertLess(base['grid_p90'],2)
        self.assertLess(timeline(groove=True)['grid_p90'],3)
        self.assertLess(timeline(skip=True)['grid_p90'],3)
        sig=dict(start=0,end=0)
        self.assertEqual(structure(base,sig),15)
        for shift in (60,120,250):
            val=timeline(shift)
            self.assertAlmostEqual(max(v for t,v in val['jumps']),shift,delta=5)
            self.assertLess(structure(val,sig),15)
        self.assertTrue(timeline(500)['bar_jumps'])

    def test_arrangement_and_aesthetic_invariance(self):
        c=timeline()
        identical=dict(section_contrast=0,repeated_fraction=1,recurrence=0)
        sig=dict(start=0,end=0,impulses_s=[])
        r=dict(clock=c,signal=sig,duration=150,peak=-2,dc=-70,
               harmony=dict(median_cents=1,tail_cents=3,jumps_pct=1),
               translation=dict(tilt_db=1,tilt_tail=2,cancellation_db=.4,severe_pct=.5),
               voice=dict(tail_db=3,gap_pct=.5),band=dict(tail_db=2,gap_pct=0),
               cuts=dict(loss_db=1),transforms=dict(up=1,down=1,faster=1,slower=1))
        baseline=scores(r)
        self.assertEqual(baseline['arrangement'],15)
        self.assertEqual(sum(WEIGHTS.values()),100)
        for profile in [identical,dict(section_contrast=2,repeated_fraction=0,recurrence=1)]:
            self.assertEqual(scores(dict(r,**profile,lufs=-30,chord_fit=0,tuning_cents=43,
                                         key_focus=0,timbre_p95=10,ridge_leaps=1,
                                         active_ratio=.1,target_bpm=87)),baseline)
        self.assertLess(scores(dict(r,peak=2))['signal'],baseline['signal'])

    def test_sustained_detuned_and_dissonant_chords(self):
        t=np.arange(10*SR)/SR
        for scale in (1,2**(.37/12)):
            x=sum(np.sin(t*2*np.pi*f*scale) for f in (441,527,706,1100))
            mag=abs(rfft(np.lib.stride_tricks.sliding_window_view(x,N)[::HOP]*np.hanning(N)))[:,:560]
            self.assertLess(instability(mag)['median_cents'],1.)
            self.assertGreater(continuity(interruptions(mag,mag)),4.9)

    def test_source_holes(self):
        x=np.ones((1000,560),'f')
        clean=interruptions(x,x)
        x[::30]*=.1
        self.assertLess(continuity(interruptions(x,x)),continuity(clean))
        self.assertEqual(continuity(interruptions(x,np.ones_like(x))),continuity(clean))

    def test_mono_translation(self):
        x=np.ones((110,10))
        self.assertLess(translation(x,.6*x)['tilt_db'],.001)
        y=x.copy()
        y[:,1]*=.01
        self.assertGreater(translation(x,y)['cancellation_db'],1)

    def test_impulse_and_silence(self):
        a=np.zeros((SR,2),'f')
        self.assertFalse(faults(a,SR)['impulses_s'])
        a[SR//2]=.8
        self.assertEqual(faults(a,SR)['impulses_s'],[.5])

    def test_repeat_cuts_and_quiet_break(self):
        sr=12000
        t=np.arange(2*sr)/sr
        loop=.25*(np.sin(440*2*np.pi*t)+np.sin(467*2*np.pi*t))
        a=np.repeat(np.tile(loop,40)[:,None],2,axis=1)
        a[32*sr:40*sr]=0
        self.assertEqual(faults(a,sr)['impulses_s'],[])
        self.assertLess(cuts(a,sr,np.arange(0,80,2))['loss_db'],.01)

    def test_false_neural_grid_flag(self):
        t=np.arange(0.,100.,.5)
        c=analyze(t,t[::4],np.zeros(int(101/DT)),100)
        self.assertFalse(c['pulse_support'])
        self.assertTrue(c['uncertain'])
