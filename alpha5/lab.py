"""Matched Alpha 4 replays and independent synthetic challenges."""
import sys
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
from alpha4.lab import fixture, CASES, score, SR as ORIGINAL
from alpha.report import write_csv
from .detect import measure, gaps, pitch, SR


def stereo(x):
    return np.column_stack([x,x]).astype('f')


def render(backing,f,depth,rate):
    t=np.arange(len(backing))/ORIGINAL
    freq=f*2**((depth*np.sin(2*np.pi*rate*t))/1200)
    lead=.16*np.sin(np.cumsum(freq)*2*np.pi/ORIGINAL)*np.sin(np.pi*(t%1))**.25
    return backing+lead.astype('f')[:,None]


def pairs():
    for root in (352,400,440):
        for case in CASES:
            yield f'root{root}',case,fixture(root,case)
    for f,rate in [(470,5),(540,5),(630,5),(505,4),(719,6.7)]:
        for depth in ([0,20,40] if rate==5 else [0,30,55]):
            yield f'lead{f}_{rate}',str(depth),render(fixture(400,'loop'),f,depth,rate)


def screen():
    base={}
    for group,case,a in pairs():
        old=score(a)
        m=measure(resample_poly(a,SR,ORIGINAL,axis=0))
        total=sum(old.values())-old['harmony']-old['performance']+m['harmony']+m['performance']
        b=base.setdefault(group,(sum(old.values()),total))
        yield dict(group=group,case=case,old=sum(old.values()),new=total,
                   old_delta=sum(old.values())-b[0],delta=total-b[1],within=int(abs(total-b[1])<=2),
                   harmony=m['harmony'],performance=m['performance'],narrow=len(m['band_ms']))


def holes():
    t=np.arange(8*SR)/SR
    for f,bed in ((440,660),(533,817),(440,450)):
        for ratio in (0,.25,.5,1,2):
            for length in (0,5,10,20,30,40,50):
                lead=.12*np.sin(f*2*np.pi*t)
                for i in range(1,8):
                    lead[i*SR:i*SR+int(length*SR/1000)]=0
                a=stereo(lead+.12*ratio*np.sin(bed*2*np.pi*t))
                obs=gaps(a)
                events=obs['hard_ms']+obs['band_ms']
                hits=sum(any(abs(j-i*1000)<=12 for j in events) for i in range(1,8)) if length else 0
                yield dict(hz=f,bed=bed,ratio=ratio,ms=length,expected=7 if length else 0,
                           hits=hits,extra=len(events)-hits,points=obs['performance'])


def modulation():
    t=np.arange(SR*8)/SR
    rng=np.random.default_rng(8001)
    noise=np.interp(t,np.arange(0,9,.025),rng.normal(size=360))
    for kind,curve in [('vibrato',np.sin(10*np.pi*t)),('bend',np.sin(2*np.pi*t)),('jitter',noise)]:
        for depth in (0,10,20,30,40,50):
            phase=np.cumsum(520*2**(depth*curve/1200))*2*np.pi/SR
            yield dict(kind=kind,cents=depth,**pitch(stereo(.2*np.sin(phase))))


if __name__=='__main__':
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=True,parents=True)
    for name,fn in [('holes',holes),('modulation',modulation),('neutrality',screen)]:
        write_csv(out/(name+'.csv'),list(fn()))
