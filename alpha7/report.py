"""Locked paired replay of the as-delivered development panel."""
import json
import sys
from pathlib import Path
import numpy as np
from alpha.report import rank, resample, write_csv
from alpha2.separate import verify
from alpha4.audit import read
from alpha4.report import frozen, load, REF, CAPS, DOMAINS, BUDGET
from alpha5.detect import SR
from alpha6.core import core, continuity as prior
from .continuity import continuity


def panel(root):
    frozen()
    for lock in ['alpha5/baseline.sha256','alpha6/baseline.sha256','alpha7/baseline.sha256']:
        for line in Path(lock).read_text().splitlines():
            sha,path=line.split(maxsplit=1)
            verify(Path(path),sha)
    inv={x['id']:x['sha256'] for x in load('pilot/v23-162.json')}
    if len(set(inv.values()))!=162:
        raise ValueError('inventory')
    base=load('alpha6/results/evidence.json')
    controls={r['track']:r for r in read(Path('alpha4/results/tracks.csv'))}
    rows=[]
    evidence={}
    for old in read(Path('alpha6/results/tracks.csv')):
        key=old['track']
        sha=inv[key]
        a=np.load(root/'replay7'/(sha+'.npy'),mmap_mode='r')
        v=load(root/'replay7'/(sha+'.json'))
        if (v['sha']!=sha or base[key]['sha']!=sha or
                base[key]['seconds']!=len(a)/SR or v['seconds']!=len(a)/SR):
            raise ValueError(key)
        before={k:float(old[k]) for k in DOMAINS}
        c=sum(float(controls[key][k]) for k in CAPS)*100/BUDGET
        if (abs(core(before)-float(old['core6']))>1e-7 or abs(c-float(old['c6']))>1e-7 or
                abs(prior(a,v['band_ms'])['performance']-before['performance'])>1e-7):
            raise ValueError('baseline drift '+key)
        d=continuity(a,v['band_ms'])
        parts=dict(before,harmony=v['harmony'],performance=d['performance'])
        def omit(k):
            return 100*np.prod([(parts[j]/w)**(w/(100-DOMAINS[k])) for j,w in DOMAINS.items() if j!=k])
        evidence[key]=dict(**v,continuity=d)
        rows.append(dict(track=key,model=old['model'],brief=old['brief'],core6=core(before),
            core7=core(parts),c7=c,**parts,prior_pitch=before['harmony'],prior_continuity=before['performance'],
            pitch_only=core(dict(before,harmony=v['harmony'])),
            gaps_only=core(dict(before,performance=d['performance'])),
            **{k:core(dict(parts,performance=d[k])) for k in ('include_all','omit_trains','joint_only')},
            no_continuity=omit('performance'),no_pitch=omit('harmony'),
            additive=sum(parts.values()),windows=v['windows'],narrow=len(d['narrow']),
            broadband=len(d['events']),periodic=sum(e['train'] for e in d['events']),
            unilateral=sum(e['channel']!='both' for e in d['events'])))
    return rows,evidence


def publish(rows,out):
    models=sorted(set(r['model'] for r in rows))
    if len(models)!=9 or [r['track'] for r in rows]!=[
            f'{g}__{m}__t{i}' for m in models for g in sorted(REF) for i in range(1,4)]:
        raise ValueError('unbalanced')
    def cube(k):
        return np.asarray([r[k] for r in rows]).reshape(9,6,3)
    fields=['core6','core7','c7','pitch_only','gaps_only','include_all','omit_trains',
            'joint_only','no_continuity','no_pitch','additive']
    means={k:cube(k).mean(axis=(1,2)) for k in fields}
    y=means['core7']
    boot=resample(cube('core7'))
    change=boot-resample(cube('core6'))
    loo=(6*y-cube('core7').mean(axis=2).T)/5
    table=[]
    for i in np.argsort(-y):
        lo,hi=np.percentile(boot[:,i],[2.5,97.5])
        dl,dh=np.percentile(change[:,i],[2.5,97.5])
        table.append(dict(model=models[i],**{k:float(v[i]) for k,v in means.items()},
            **{k+'_rank':rank(means[k])[i] for k in fields},delta=y[i]-means['core6'][i],
            delta_lo=dl,delta_hi=dh,lo=lo,hi=hi,omit_best=rank(loo)[:,i].min(),
            omit_worst=rank(loo)[:,i].max(),**{k:cube(k)[i].mean() for k in
            [*DOMAINS,'prior_pitch','prior_continuity']}))
    comparisons=[]
    for i,m in enumerate(models):
        for j in range(i):
            lo,hi=np.percentile(boot[:,i]-boot[:,j],[2.5,97.5])
            comparisons.append(dict(a=m,b=models[j],gap=y[i]-y[j],lo=lo,hi=hi))
    write_csv(out/'comparison.csv',table)
    write_csv(out/'contrasts.csv',comparisons)
    write_csv(out/'tracks.csv',rows)
    distribution=[]
    for k,cap in [('core6',100),('core7',100),('prior_pitch',15),('harmony',15),
                  ('prior_continuity',10),('performance',10)]:
        x=cube(k)
        distribution.append(dict(metric=k,cap=cap,mean=x.mean(),median=np.median(x),
            exact=int((x==cap).sum()),display=int((np.round(x,2)==cap).sum()),
            within_one_percent=int((x>=.99*cap).sum()),at_least_90pct=int((x>=.9*cap).sum())))
    write_csv(out/'distribution.csv',distribution)


if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True,parents=True)
    rows,data=panel(root)
    publish(rows,out)
    (out/'evidence.json').write_text(json.dumps(data,sort_keys=True,allow_nan=False,indent=1)+'\n')
