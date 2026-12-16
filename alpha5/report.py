"""Reconcile locked evidence, apply two replacements, compare at paired brief level."""
import json
import sys
from pathlib import Path
import numpy as np
from alpha.report import write_csv, resample, rank
from alpha2.separate import verify
from alpha4.report import DOMAINS, CAPS, BUDGET, REF, frozen
from alpha4.audit import read


def build(root):
    frozen()
    for line in Path('alpha5/baseline.sha256').read_text().splitlines():
        sha,name=line.split(maxsplit=1)
        verify(Path(name),sha)
    old=read(Path('alpha4/results/tracks.csv'))
    inv={r['id']:r['sha256'] for r in json.loads(Path('pilot/v23-162.json').read_text())}
    prior=json.loads(Path('alpha/results/measurements.json').read_text())
    records=[]
    evidence={}
    for r in old:
        key=r['track']
        sha=inv[key]
        d=json.loads((root/'direct5final'/(sha+'.json')).read_text())
        if d['sha']!=sha or abs(d['duration']-prior[key]['duration'])>.05:
            raise ValueError(key)
        evidence[key]=d
        c=sum(float(r[k]) for k in CAPS)*100/BUDGET
        oldparts={k:float(r[k]) for k in DOMAINS}
        h=d['harmony']-oldparts['harmony']
        p=d['performance']-oldparts['performance']
        parts=dict(oldparts,harmony=d['harmony'],performance=d['performance'])
        if (not all(0<=parts[k]<=v for k,v in DOMAINS.items()) or
            abs(c-float(r['c4']))>1e-8 or abs(sum(oldparts.values())-float(r['core4']))>1e-8):
            raise ValueError('score mismatch '+key)
        total=sum(parts.values())
        records.append(dict(track=key,model=r['model'],brief=r['brief'],core4=float(r['core4']),
                            core5=total,c5=c,harmony_delta=h,continuity_delta=p,
                            no_harmony=(total-d['harmony'])*100/85,
                            no_continuity=(total-d['performance'])*100/90,
                            pitch_only=total-p,gaps_only=total-h,
                            broadband=len(d['hard_ms']),narrow=len(d['band_ms']),**parts))
    return records,evidence


def report(rows,out):
    models=sorted(set(r['model'] for r in rows))
    if len(models)!=9 or [r['track'] for r in rows]!=[
            f'{g}__{m}__t{i}' for m in models for g in sorted(REF) for i in (1,2,3)]:
        raise ValueError('unbalanced')
    def cube(k):
        return np.array([r[k] for r in rows]).reshape(9,6,3)
    fields=['core4','core5','c5','pitch_only','gaps_only','no_harmony','no_continuity']
    means={k:cube(k).mean(axis=(1,2)) for k in fields+['harmony_delta','continuity_delta']}
    boot=resample(cube('core5'))
    change=boot-resample(cube('core4'))
    y=means['core5']
    loo=(6*y-cube('core5').mean(axis=2).T)/5
    table=[]
    for i in np.argsort(-y):
        lo,hi=np.percentile(change[:,i],[2.5,97.5])
        table.append(dict(model=models[i],**{k:float(v[i]) for k,v in means.items()},
                      **{k+'_rank':rank(means[k])[i] for k in fields},
                      delta=y[i]-means['core4'][i],delta_lo=lo,delta_hi=hi,
                      best_omit=rank(loo)[:,i].min(),worst_omit=rank(loo)[:,i].max(),
                      hard=cube('broadband')[i].sum(),band=cube('narrow')[i].sum()))
    pairs=[]
    for i,m in enumerate(models):
        for j in range(i):
            lo,hi=np.percentile(boot[:,i]-boot[:,j],[2.5,97.5])
            pairs.append(dict(a=m,b=models[j],gap=y[i]-y[j],lo=lo,hi=hi))
    write_csv(out/'comparison.csv',table)
    write_csv(out/'contrasts.csv',pairs)


if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True,parents=True)
    rows,evidence=build(root)
    report(rows,out)
    write_csv(out/'tracks.csv',rows)
    (out/'evidence.json').write_text(json.dumps(evidence,sort_keys=True,allow_nan=False,indent=1)+'\n')
