"""Alpha 6 regression replay plus new AM and joint vibrato controls."""
from multiprocessing import Pool
from pathlib import Path
import sys
import numpy as np
from scipy.signal import resample_poly
from alpha.report import write_csv
from alpha4.lab import fixture, SR
from alpha5.detect import gaps, SR as RATE
from alpha5.lab import render
from alpha6.lab import controls
from alpha6.core import core
from .pitch import pitch
from .continuity import continuity


def fixtures():
    yield from controls()
    for root in (383,453):
        a=render(fixture(root,'loop'),root+195,32,5.2)
        t=np.arange(len(a))/SR
        for name,rate,amount in [('dry',0,0),('slow',3.2,.42),('fast',8.1,.39),('deep',5.8,.50)]:
            gain=1-amount+amount*np.cos(2*np.pi*rate*t)
            yield f'combined{root}',name,a*gain.astype('f')[:,None]


def trial(args):
    group,case,a=args
    try:
        # Reconstruct all unaffected pillars identically to the Alpha 6 lab.
        # Alpha 6's evaluator also calls the old pitch gate, so use its DSP
        # stages directly for the intentionally unscorable cases.
        from alpha6.lab import direct,spectrum,bands,translation,db,faults,cuts,transformations,scores
        beats=np.arange(0,48,.5)
        raw=direct(spectrum(a),dict(beat_times=beats,downbeat_times=beats[::4]),48)
        x=resample_poly(a,RATE,SR,axis=0)
        raw.update(duration=48,peak=db(max(np.max(abs(resample_poly(c,4,1))) for c in a.T)),
                   dc=db(abs(a.mean(axis=0,dtype=float)).max()),translation=translation(*bands(a)),
                   signal=faults(a,SR),cuts=cuts(a,SR,beats[::4]),
                   transforms=transformations(resample_poly(a.mean(axis=1),RATE,SR)))
        parts=scores(raw)
        parts['structure']=parts.pop('arrangement')
        p=pitch(x)
        parts['harmony']=p['harmony']
        parts['performance']=continuity(x,gaps(x)['band_ms'])['performance']
        return group,case,parts,p['windows']
    except ValueError as exc:
        if str(exc)!='insufficient pitch evidence':
            raise
        return group,case,None,0


def screen():
    base={}
    with Pool(3) as pool:
        for group,case,parts,n in pool.imap(trial,fixtures()):
            print(group,case,flush=True)
            if parts is None:
                yield dict(group=group,case=case,score=None,windows=n,delta=None,within=None)
                continue
            y=core(parts)
            ref=base.setdefault(group,y)
            yield dict(group=group,case=case,score=y,windows=n,delta=y-ref,
                       within=int(abs(y-ref)<=2),**parts)


if __name__=='__main__':
    out=Path(sys.argv[1])
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'neutrality.csv',list(screen()))
