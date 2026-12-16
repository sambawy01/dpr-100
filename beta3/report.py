"""Reconcile the fixed comparator and publish paired provisional results."""
from pathlib import Path
import json, sys
import numpy as np
from alpha.report import write_csv,rank,resample
from alpha4.report import DOMAINS,REF
from alpha4.audit import read
from alpha6.core import core
from beta1.report import bootstrap,compare
from beta2.replay import verify
from .ensemble import fuse
from .phase import phase


def reconcile(folder,out):
    for lock in ('beta3','beta2','beta1'):
        for line in Path(lock+'/baseline.sha256').read_text().splitlines():
            sha,path=line.split(maxsplit=1)
            verify(Path(path),sha)
    base=json.loads(Path('beta2/results/evidence.json').read_text())
    tracks={r['track']:r for r in read(Path('alpha7/results/tracks.csv'))}
    refs={r['sha256']:r for r in read(Path('beta1/results/references.csv'))}
    evidence={}
    def one(r):
        sha=r['sha']
        d=json.loads((folder/(sha+'.json')).read_text())
        b=base[sha]
        if sha!=d['sha'] or abs(b['seconds']-d['seconds'])>.01 or sha in evidence:
            raise ValueError('mismatched recording')
        s=fuse(b['times'],d)
        check,alt=phase(s['events'],np.load(folder/(sha+'.npy')))
        evidence[sha]=dict(consensus=s.pop('events'),multi=d['multi'],dp=d['dp'],
                           alternative=alt if check['flag']=='competing' else [],
                           strength=d['multi_strength'])
        if 'track' in r:
            initial=tracks[r['track']]
            info={k:r[k] for k in ('track','model','brief','dpr_c')}
        else:
            initial=refs[sha]
            info={k:r[k] for k in ('artist','title')}
        parts={k:float(initial[k]) for k in DOMAINS}
        old=float(r['adaptive'])
        y=core(dict(parts,timing=old))
        if abs(y-float(r['core2']))>1e-7:
            raise ValueError('Beta 2 mismatch')
        accepted=s['timing'] is not None
        value=core(dict(parts,timing=s['timing'])) if accepted else None
        return dict(**info,sha=sha,core2=y,core3_observed=value,provisional=value if accepted else y,
            lower=value if accepted else 0.,upper=value if accepted else core(dict(parts,timing=20.)),
            beta2_timing=old,**s,phase=check['flag'],on=check['on'],between=check['between'])
    rows=[one(r) for r in read(Path('beta2/results/tracks.csv'))]
    titles=[one(r) for r in read(Path('beta2/results/references.csv'))]
    if len(evidence)!=201:
        raise ValueError('inventory')
    (out/'events.json').write_text(json.dumps(evidence,allow_nan=False,sort_keys=True))
    write_csv(out/'references.csv',titles)
    return rows,titles


def publish(rows,titles,out):
    models=sorted({r['model'] for r in rows})
    if len(models)!=9 or [r['track'] for r in rows]!=[f'{g}__{m}__t{i}' for m in models
              for g in sorted(REF) for i in range(1,4)]:
        raise ValueError('panel')
    def cube(k):
        return np.array([r[k] for r in rows]).reshape(9,6,3)
    status=cube('confidence')
    accepted=status!='abstain'
    common=np.all(accepted,axis=0)
    y=cube('provisional')
    draws={k:resample(cube(k)) for k in ['core2','provisional']}
    for name,key in [('ref2','core2'),('ref3','provisional')]:
        mats=[compare(cube(key),np.array([r[key] for r in titles if r['artist']==artist]))
              for artist in ('Kevin MacLeod','Scott Buckley')]
        draws[name]=bootstrap(mats)
        for i,r in enumerate(rows):
            r[name]=np.mean([m.mean(-1).flat[i] for m in mats])
    for r,t in zip(rows,read(Path('beta2/results/tracks.csv')),strict=True):
        if abs(r['ref2']-float(t['ref2']))>1e-7:
            raise ValueError('catalog drift')
    write_csv(out/'tracks.csv',rows)
    means={k:cube(k).mean((1,2)) for k in [*draws,'lower','upper']}
    if common.any():
        means['matched']=y[:,common].mean(1)
        means['matched_old']=cube('core2')[:,common].mean(1)
    means['high_only_fallback']=np.where(status=='high',y,cube('core2')).mean((1,2))
    table=[]
    contrasts=[]
    order=np.argsort(-means['provisional'])
    for pos,i in enumerate(order):
        entry=dict(model=models[i],high=int((status[i]=='high').sum()),accepted=int(accepted[i].sum()),
                   common=int(common.sum()),observed_mean=y[i][accepted[i]].mean() if accepted[i].any() else None)
        for k,m in means.items():
            entry[k]=m[i]
            if k not in ('lower','upper'):
                entry[k+'_rank']=rank(m)[i]
        entry['delta']=means['provisional'][i]-means['core2'][i]
        entry['delta_lo'],entry['delta_hi']=np.percentile(draws['provisional'][:,i]-draws['core2'][:,i],[2.5,97.5])
        table.append(entry)
        for j in order[pos+1:]:
            pair=dict(a=models[i],b=models[j])
            for k in ('provisional','ref3'):
                pair[k]=means[k][i]-means[k][j]
                pair[k+'_lo'],pair[k+'_hi']=np.percentile(draws[k][:,i]-draws[k][:,j],[2.5,97.5])
            contrasts.append(pair)
    write_csv(out/'comparison.csv',table)
    write_csv(out/'contrasts.csv',contrasts)


if __name__=='__main__':
    folder,out=map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True)
    publish(*reconcile(folder,out),out)
