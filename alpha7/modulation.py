"""How much does gain modulation alone change pitch and continuity estimates?"""
from pathlib import Path
import sys
import numpy as np
from alpha.report import write_csv
from alpha4.report import load
from alpha5.detect import SR, gaps, pitch as prev_pitch
from alpha6.core import continuity as prev_gaps
from .pitch import pitch
from .continuity import continuity


def measure(x):
    narrow=gaps(x)['band_ms']
    values={}
    for label,tracker,detector in [('a6',prev_pitch,prev_gaps),('a7',pitch,continuity)]:
        try:
            values[label+'_pitch']=tracker(x)['harmony']
        except ValueError as exc:
            if str(exc)!='insufficient pitch evidence':
                raise
            values[label+'_pitch']=None
        values[label+'_continuity']=detector(x,narrow)['performance']
    return values


def overlay(root):
    t=np.arange(12*SR)/SR
    for row in load('pilot/v23-162.json'):
        sha=row['sha256']
        x=np.load(root/'replay7'/(sha+'.npy'),mmap_mode='r')[45*SR:57*SR]
        if len(x)!=len(t):
            raise ValueError(sha)
        rng=np.random.default_rng(int(sha[-12:],16))
        hz=rng.uniform(4,8)
        depth=rng.uniform(.34,.46)
        gain=1-depth+depth*np.sin(2*np.pi*hz*t+rng.uniform(0,2*np.pi))
        initial=measure(x)
        after=measure(x*gain.astype('f')[:,None])
        yield dict(track=row['id'],hz=hz,depth=depth,**initial,
                   **{'wet_'+k:v for k,v in after.items()})


def pitch_control():
    t=np.arange(SR*8)/SR
    rng=np.random.default_rng(70012)
    jitter=np.interp(t,np.arange(0,9,.025),rng.normal(size=360))
    for shape,curve in [('vibrato',np.sin(10*np.pi*t)),('glide',t/8),('jitter',jitter)]:
        for depth in [0,10,20,30,40,50]:
            phase=np.cumsum(535*2**(curve*depth/1200))*2*np.pi/SR
            for d in [0,.4]:
                tone=.15*(1-d+d*np.sin(2*np.pi*6*t))*np.sin(phase)
                x=np.column_stack([tone,tone]).astype('f')
                yield dict(shape=shape,cents=depth,am=d,**pitch(x))


if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    write_csv(out/'pitch.csv',list(pitch_control()))
    write_csv(out/'tremolo.csv',list(overlay(root)))
