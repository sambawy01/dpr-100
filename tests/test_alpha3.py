import unittest
import numpy as np
from scipy.signal import resample_poly
from alpha3.repairs import physical,side_trials,db
from alpha3.core import calibration,grid_trials
from alpha3.controls import text_scores,chord_credit,key_credit,CAPS,PLAN,REF,EXT,evaluate


class Alpha3(unittest.TestCase):
    def test_gain_dc_and_edges(self):
        sr=16000
        wave=np.tile((1.14*np.sin(2*np.pi*330*np.arange(sr)/sr)+.015)[:,None],(1,2))
        wave.setflags(write=False)
        result=physical(wave,sr,2.)
        self.assertLess(result['gain_db'],0)
        self.assertLess(result['dc_after'],-65)
        self.assertAlmostEqual(result['start_after'],0,places=7)
        self.assertEqual(result['end_after'],0)
        self.assertAlmostEqual(result['peak_after'],-.2)
        self.assertAlmostEqual(wave.mean(),.015)

    def test_noop(self):
        x=np.zeros((8000,2))
        self.assertEqual(physical(x,8000,-100)['actions'],0)

    def test_gain_linearity(self):
        sr=12000
        x=np.sin(np.arange(sr)*2*np.pi*310/sr)*1.08
        x[-1]=0
        peak=db(max(abs(resample_poly(x,4,1))))
        r=physical(np.stack((x,x),axis=1),sr,peak)
        y=resample_poly(x*10**(r['gain_db']/20),4,1)
        self.assertAlmostEqual(db(max(abs(y))),r['peak_after'],places=5)

    def test_stereo(self):
        a=np.ones((220,10))
        self.assertTrue(all(x['energy_fraction']==0 for x in side_trials(a,a)))
        b=a.copy()
        b[:,:2]=.02
        trials=side_trials(a,b)
        self.assertLess(trials[2]['measured']['cancellation_db'],trials[0]['measured']['cancellation_db'])

    def test_burden(self):
        unit,fixtures=calibration()
        self.assertEqual(len(fixtures),18)
        self.assertAlmostEqual(unit*19,10)
        t=np.arange(300)*.5
        c=dict(bpm=120,groove_ms=[0]*4,uncertain=True)
        self.assertFalse(grid_trials(t,c))
        c['uncertain']=False
        t[1::2]+=.05
        self.assertGreater(grid_trials(t,c)[0]['p90'],45)

    def test_controls(self):
        self.assertEqual(sum(CAPS.values()),100)
        self.assertEqual(set(PLAN),set(REF))
        for i,g in enumerate(PLAN):
            chords=PLAN[g][0]
            obs=[[j,chords[(j+1)%4],np.ones(12)] for j in range(32)]
            self.assertEqual(chord_credit(obs,chords,EXT[i]),1)
            self.assertLess(chord_credit([[k,(q+2)%24,p] for k,q,p in obs],chords,EXT[i]),1)
        self.assertEqual(key_credit(0,0),15)
        self.assertEqual(key_credit(19,0),8)
        self.assertEqual(key_credit(2,0),0)

    def test_lyrics(self):
        text='[Verse] a bird is rising [Chorus] come back home again [Chorus] come back home again'
        complete=[{'text':'a bird is rising come back home again come back home again'}]
        self.assertEqual(text_scores(text,complete)[:2],(1,1))
        self.assertEqual(text_scores(text,[{'text':'come back home again'}])[1],1/3)
        self.assertEqual(text_scores(text,[{'text':'unrelated words'}])[0],0)

    def test_exact_target(self):
        for j,(g,brief) in enumerate(REF.items()):
            from dpr100 import parse_key_string
            chords,styles,inst,voice,lu=PLAN[g]
            vocal=brief['lyrics']
            import re
            segments=[{'text':re.sub(r'\[.*?\]','',vocal)}]
            raw=dict(clock=dict(bpm=brief['bpm'],bar_support=1),
                     duration=150,peak=-1,translation=dict(cancellation_db=0))
            tags=dict(gender={voice:1},mtg_jamendo_genre={k:1 for k in styles.split()},
                      mtg_jamendo_instrument={k:1 for k in inst.replace('|',' ').split()},
                      percussion=[1]*14+[0]*3+[1]*9)
            k,m=parse_key_string(brief['key'])
            notes=dict(key=k*2+int(m),margin=1,bar_sec=2,intro=8,outro=8,tuning=0,vocal_fraction=.6,
                       bars=[[i,chords[i%4],[1]*12] for i in range(20)])
            vals,_=evaluate(g,raw,dict(lufs=lu),notes,tags,dict(segments=segments))
            self.assertAlmostEqual(sum(vals.values()),100)
