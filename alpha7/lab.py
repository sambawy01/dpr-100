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
from alpha4.audit import read
from alpha2.clock import analyze, pulse
from alpha2.score import utility, structure

# Reuse the five unchanged measurements on identical reference recordings.
CACHE={(r['group'],r['case']):r for r in read(Path('alpha6/results/neutrality.csv')) if r['status']=='scored'}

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


def unaffected(r):
    """Unchanged Alpha 2 equations without the obsolete pitch or gap gates."""
    c,s,m=r['clock'],r['signal'],r['translation']
    timing=(9*utility(c['grid_p90'],90,12)+6*utility(c['grid_p50'],45,6)
            +5*utility(c['jitter_ms'],40,12))
    integrity=structure(c,s)
    # Only delivery risks, no width/brightness, crest factor or loudness target.
    signal=(6*utility(r['peak'],1.25)+4*utility(10**(r['dc']/20),.003)
            +5*utility(len(s['impulses_s'])*60/r['duration'],2))
    mix=(3*utility(m['tilt_db'],1.5)+4*utility(m['tilt_tail'],2)
         +3*utility(m['cancellation_db'],1)+2*utility(m['severe_pct'],10))
    editing=(2*utility(c['markers'],12)+2*utility(c['held_ms'],50,18)
             +3*utility(r['cuts']['loss_db'],3)
             +sum(1.5*utility(r['transforms'][k],3)
                  for k in ('up','down','faster','slower')))
    return dict(timing=timing,structure=integrity,signal=signal,mix=mix,editing=editing)


def trial(args):
    group,case,a=args
    try:
        from alpha6.lab import spectrum,bands,translation,db,faults,cuts,transformations
        x=resample_poly(a,RATE,SR,axis=0)
        if (group,case) in CACHE:
            r=CACHE[group,case]
            parts={k:float(r[k]) for k in ('timing','structure','signal','mix','editing')}
        else:
            beats=np.arange(0,48,.5)
            clock=analyze(beats,beats[::4],pulse(spectrum(a)),48)
            raw=dict(clock=clock,duration=48,peak=db(max(np.max(abs(resample_poly(c,4,1))) for c in a.T)),
                     dc=db(abs(a.mean(axis=0,dtype=float)).max()),translation=translation(*bands(a)),
                     signal=faults(a,SR),cuts=cuts(a,SR,beats[::4]),
                     transforms=transformations(resample_poly(a.mean(axis=1),RATE,SR)))
            parts=unaffected(raw)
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
