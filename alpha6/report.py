"""Reconcile the development corpus, decompose score changes and audit uncertainty."""
import json
import sys
from pathlib import Path

import numpy as np

from alpha.report import rank, resample, write_csv
from alpha2.score import scores
from alpha2.separate import verify
from alpha3.core import best, calibration
from alpha4.audit import read
from alpha4.report import frozen, load, REF, CAPS, DOMAINS, BUDGET
from alpha5.detect import SR
from .core import continuity, core


def panel(root):
    frozen()
    for lock in ['alpha5/baseline.sha256','alpha6/baseline.sha256']:
        for line in Path(lock).read_text().splitlines():
            sha,path=line.split(maxsplit=1)
            verify(Path(path),sha)
    old=load('alpha/results/measurements.json')
    raw=load('alpha2/results/measurements.json')
    direct=load('alpha4/results/evidence.json')
    controls={r['track']:r for r in read(Path('alpha4/results/tracks.csv'))}
    inv={x['id']:x['sha256'] for x in load('pilot/v23-162.json')}
    if len(set(inv.values()))!=162:
        raise ValueError('inventory')
    rows=[]
    evidence={}
    unit,_=calibration()
    for previous in read(Path('alpha5/results/tracks.csv')):
        key=previous['track']
        sha=inv[key]
        a=np.load(root/'replay6'/(sha+'.npy'),mmap_mode='r')
        v=load(root/'replay6'/(sha+'.json'))
        trials=load(root/'repair3'/(sha+'.json'))
        if (any(d['sha']!=sha for d in [v,trials,direct[key]])
                or old[key]['sha256']!=sha or raw[key]['sha256']!=sha
                or len(a)/SR!=v['duration'] or abs(v['duration']-old[key]['duration'])>.05):
            raise ValueError('audio mismatch '+key)
        # Replace all separated features with frozen direct evidence before scoring.
        record={k:raw[key][k] for k in ('duration','signal','translation','peak','dc','transforms','cuts')}
        record.update(direct[key]['raw'])
        prepared,_=best(record,old[key]['beat_times'],trials,unit)
        delivered=scores(record)
        for parts in (delivered,prepared):
            parts['structure']=parts.pop('arrangement')
            parts.update(harmony=v['harmony'],performance=v['performance'])
        c=sum(float(controls[key][k]) for k in CAPS)*100/BUDGET
        if (abs(float(previous['c5'])-c)>1e-7 or
            any(abs(prepared[k]-float(previous[k]))>1e-6 for k in DOMAINS)):
            raise ValueError('baseline mismatch '+key)
        result=continuity(a,v['band_ms'])
        parts=dict(delivered,performance=result['performance'])
        y=core(parts)
        rate=result['units_per_minute']
        all_units=sum(min(1,(e['depth']-8)/24)**2 * min(1,(e['width']/10)**.5)
                      for e in result['events'])+.5*len(result['narrow'])
        rows.append(dict(track=key,model=previous['model'],brief=previous['brief'],
            core5=sum(prepared.values()),delivered5=sum(delivered.values()),additive6=sum(parts.values()),
            core6=y,c6=c,old_continuity=v['performance'],**parts,
            rms=core(parts,2),geo_old_continuity=core(delivered),geo_prepared=core(dict(prepared,performance=parts['performance'])),
            intermediate=core(parts,1.5),strict=core(parts,3),
            half_rate=core(dict(parts,performance=10/(1+rate/12))),
            double_rate=core(dict(parts,performance=10/(1+rate/3))),
            charge_trains=core(dict(parts,performance=10/(1+all_units*10/v['duration']))),
            cues=len(result['events']),trains=sum(x['train'] for x in result['events']),
            narrow=len(result['narrow']),rate=rate))
        evidence[key]=dict(sha=sha,seconds=v['duration'],**result)
    return rows,evidence


def publish(rows,out):
    models=sorted(set(r['model'] for r in rows))
    if len(models)!=9 or [r['track'] for r in rows]!=[
            f'{g}__{m}__t{i}' for m in models for g in sorted(REF) for i in range(1,4)]:
        raise ValueError('unbalanced')
    def cube(k):
        return np.asarray([r[k] for r in rows]).reshape(9,6,3)
    fields=['core5','delivered5','additive6','core6','c6','rms','geo_old_continuity',
            'geo_prepared','intermediate','strict','half_rate','double_rate','charge_trains']
    z={k:cube(k).mean(axis=(1,2)) for k in fields}
    y=z['core6']
    draws=resample(cube('core6'))
    loo=(6*y-cube('core6').mean(axis=2).T)/5
    summary=[]
    for i in np.argsort(-y):
        lo,hi=np.percentile(draws[:,i],[2.5,97.5])
        summary.append(dict(model=models[i],**{k:z[k][i] for k in fields},
            **{k+'_rank':rank(z[k])[i] for k in fields},delta=y[i]-z['core5'][i],
            lo=lo,hi=hi,omit_best=rank(loo)[:,i].min(),omit_worst=rank(loo)[:,i].max(),
            perfect=int((cube('performance')[i]==10).sum()),
            **{k:cube(k)[i].mean() for k in DOMAINS}))
    contrasts=[]
    for i,m in enumerate(models):
        for j in range(i):
            lo,hi=np.percentile(draws[:,i]-draws[:,j],[2.5,97.5])
            contrasts.append(dict(a=m,b=models[j],gap=y[i]-y[j],lo=lo,hi=hi))
    write_csv(out/'comparison.csv',summary)
    write_csv(out/'contrasts.csv',contrasts)
    write_csv(out/'tracks.csv',rows)


if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True,parents=True)
    rows,data=panel(root)
    publish(rows,out)
    (out/'evidence.json').write_text(json.dumps(data,sort_keys=True,allow_nan=False,indent=1)+'\n')
