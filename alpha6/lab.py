"""Regression fixtures and expanded musical controls, known beats as in Alpha 4."""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
from alpha.features import transformations, RATE
from alpha.report import write_csv
from alpha2.extract import faults, cuts
from alpha2.sources import translation
from alpha2.score import scores
from alpha3.repairs import db
from alpha4.lab import fixture, SR, bands, direct, spectrum
from alpha5.lab import pairs, measure
from .core import core, continuity


def evaluate(a):
    beats=np.arange(0,48,.5)
    raw=direct(spectrum(a),dict(beat_times=beats,downbeat_times=beats[::4]),48)
    peak=db(max(np.max(abs(resample_poly(x,4,1))) for x in a.T))
    raw.update(duration=48,peak=peak,dc=db(abs(a.mean(axis=0,dtype=float)).max()),
               translation=translation(*bands(a)),signal=faults(a,SR),
               cuts=cuts(a,SR,beats[::4]),transforms=transformations(resample_poly(a.mean(axis=1),RATE,SR)))
    parts=scores(raw)
    parts['structure']=parts.pop('arrangement')
    audio=resample_poly(a,RATE,SR,axis=0)
    old=measure(audio)
    parts['harmony']=old['harmony']
    parts['performance']=continuity(audio,old['band_ms'])['performance']
    return parts


def controls():
    yield from pairs()
    # Extra roots outside the original controls for a fresh regression check.
    for root in (375,465):
        for case in ('loop','progression','evolving','swing','sparse','dense','wide','quiet','room','saturation'):
            yield f'check{root}',case,fixture(root,case)
    for root in (352,400,440):
        a=fixture(root,'loop')
        t=np.arange(len(a))/SR
        for name,gain in [('dry',np.ones(len(t))),
                          ('sidechain',1-.85*np.exp(-(t%.5)*14)),
                          ('gate',((t%.5)<.46).astype(float)),
                          ('tremolo',.6+.4*np.sin(2*np.pi*6*t)),
                          ('mild_tremolo',.85+.15*np.sin(2*np.pi*6*t))]:
            yield 'fx'+str(root),name,a*gain.astype('f')[:,None]


def trial(args):
    group,case,a=args
    try:
        return group,case,evaluate(a)
    except ValueError as exc:
        if str(exc)!='insufficient pitch evidence':
            raise
        return group,case,None


def screen():
    base={}
    with Pool(3) as pool:
        for group,case,parts in pool.imap(trial,controls()):
            print(group,case,flush=True)
            if parts is None:
                yield dict(group=group,case=case,status='insufficient pitch evidence',
                           score=None,delta=None,within=None,additive=None)
                continue
            y=core(parts)
            ref=base.setdefault(group,y)
            yield dict(group=group,case=case,status='scored',score=y,delta=y-ref,
                       within=int(abs(y-ref)<=2),additive=sum(parts.values()),**parts)


if __name__=='__main__':
    path=Path(sys.argv[1])
    path.mkdir(exist_ok=True,parents=True)
    write_csv(path/'neutrality.csv',list(screen()))
