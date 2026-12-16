"""Short-cut localization, dose response and rhythmic ambiguity."""
from pathlib import Path
import json
import sys
import numpy as np
from alpha.report import write_csv
from alpha5.detect import gaps, SR
from .core import continuity, MS


def probe(x):
    old=gaps(x)
    d=continuity(x,old['band_ms'])
    events=d['events']
    return dict(alpha5=old['hard_ms']+old['band_ms'],
                alpha6=[e['ms'] for e in events]+d['narrow'],
                charged=[e['ms'] for e in events if e['units']>0]+d['narrow']),d['performance']


def hits(indices,t):
    return int(any(abs(i-t)<=12 for i in indices))


def challenge(root):
    for d in json.loads(Path('pilot/v23-162.json').read_text()):
        sha=d['sha256']
        audio=np.load(root/'replay6'/(sha+'.npy'),mmap_mode='r')
        rng=np.random.default_rng(int(sha[:12],16))
        for block,begin in [('fixed',30),('randomized',60)]:
            x=audio[begin*SR:(begin+8)*SR]
            if len(x)!=8*SR:
                raise ValueError(d['id'])
            original,baseline=probe(x)
            widths=[5,10,20,50]
            times=np.arange(1000,8000,2000)
            if block=='randomized':
                times+=rng.integers(-520,521,size=4)
                rng.shuffle(widths)
            for db in ([100] if block=='fixed' else [12,18,24,100]):
                a=x.copy()
                for t,w in zip(times,widths):
                    a[t*MS:(t+w)*MS]*=0 if db==100 else 10**(-db/20)
                new,score=probe(a)
                for t,w in zip(times,widths):
                    yield dict(track=d['id'],block=block,ms=w,start=t,depth='cut' if db==100 else db,
                               **{k:hits(v,t) for k,v in new.items()},
                               **{'original_'+k:hits(v,t) for k,v in original.items()},
                               excerpt_delta=score-baseline)


def sweep():
    rng=np.random.default_rng(605)
    t=np.arange(12*SR)/SR
    x=np.column_stack([.08*np.sin(2*np.pi*f*t) for f in [440,610]])
    x=(x+.02*rng.standard_normal(x.shape)).astype('f')
    for periodic in (False,True):
        times=[1000,2000,3000,4000,5000,6000] if periodic else [1067,2285,3641,4318,6280,8740]
        for db in range(0,43,3):
            a=x.copy()
            for start in times:
                a[MS*start:MS*(start+20)]*=10**(-db/20)
            events,score=probe(a)
            yield dict(periodic=int(periodic),db=db,score=score,
                       **{k:len(v) for k,v in events.items()})


if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'attenuation.csv',list(sweep()))
    write_csv(out/'challenge.csv',list(challenge(root)))
