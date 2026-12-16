"""Reference win rates with paired uncertainty conditional on two catalogs."""
import json, sys
from pathlib import Path
import numpy as np
from alpha.report import rank, write_csv
from alpha4.audit import read
from alpha4.report import DOMAINS, REF
from alpha6.core import core
from alpha2.separate import verify


def compare(x,y):
    return 100*(x[...,None]>y)+50*(x[...,None]==y)


def bootstrap(matrices,n=10000):
    rng=np.random.default_rng(31001)
    draws=[]
    for start in range(0,n,100):
        size=min(n-start,100)
        b=rng.integers(6,size=(size,1,6,1))
        t=rng.integers(3,size=(size,9,6,3))
        draws_by_artist=[]
        for mat in matrices:
            w=rng.multinomial(mat.shape[-1],np.ones(mat.shape[-1])/mat.shape[-1],size)/mat.shape[-1]
            per_track=(w@mat.reshape(162,-1).T).reshape(size,9,6,3)
            draws_by_artist.append(per_track[np.arange(size)[:,None,None,None],
                np.arange(9)[None,:,None,None],b,t].mean(axis=(2,3)))
        draws.append(np.mean(draws_by_artist,axis=0))
    return np.concatenate(draws)


def report(fresh,out):
    for line in Path('beta1/baseline.sha256').read_text().splitlines():
        sha,path=line.split(maxsplit=1)
        verify(Path(path),sha)
    for name in ['tracks.csv','evidence.json','comparison.csv','contrasts.csv','distribution.csv']:
        if (fresh/name).read_bytes()!=(Path('alpha7/results')/name).read_bytes():
            raise ValueError('replay drift '+name)
    rows=read(fresh/'tracks.csv')
    models=sorted({r['model'] for r in rows})
    if len(models)!=9 or [r['track'] for r in rows]!=[
            f'{g}__{m}__t{i}' for m in models for g in sorted(REF) for i in range(1,4)]:
        raise ValueError('panel mismatch')
    refs=read(out/'references.csv')
    inv=json.loads(Path('beta1/catalog.json').read_text())
    if len({r['sha256'] for r in refs})!=39 or any(
            (r['sha256'],r['artist'])!=(d['sha256'],d['artist']) for r,d in zip(refs,inv,strict=True)):
        raise ValueError('reference mismatch')
    for r in rows+refs:
        if abs(core({k:float(r[k]) for k in DOMAINS})-float(r.get('core7',r.get('core'))))>1e-8:
            raise ValueError('core mismatch')
    artists=['Kevin MacLeod','Scott Buckley']
    def matrices(metric):
        scores=np.array([float(r['core7' if metric=='core' else metric]) for r in rows]).reshape(9,6,3)
        return [compare(scores,np.array([float(r[metric]) for r in refs if r['artist']==a])) for a in artists]
    # Post hoc scope diagnostic. Other pillars may still depend on timing.
    for r in rows+refs:
        r['omit_timing']=100*np.prod([(float(r[k])/w)**(w/80)
                                       for k,w in DOMAINS.items() if k!='timing'])
    write_csv(out/'catalog_summary.csv',[dict(artist=a,n=sum(r['artist']==a for r in refs),
        **{k:np.mean([float(r[k]) for r in refs if r['artist']==a])
           for k in ['core',*DOMAINS,'omit_timing']}) for a in artists])
    mats=matrices('core')
    boot=bootstrap(mats)
    ranks=rank(boot)
    core_values=np.array([float(r['core7']) for r in rows]).reshape(9,6,3)
    fields=dict(core=core_values,macLeod=mats[0].mean(-1),buckley=mats[1].mean(-1))
    fields['relative']=(fields['macLeod']+fields['buckley'])/2
    for k in [*DOMAINS,'omit_timing']:
        fields[k+'_relative']=np.mean([v.mean(-1) for v in matrices(k)],axis=0)
    write_csv(out/'tracks.csv',[dict(track=r['track'],model=r['model'],brief=r['brief'],dpr_c=r['c7'],
        **{k:v.flat[i] for k,v in fields.items()}) for i,r in enumerate(rows)])
    means={k:v.mean(axis=(1,2)) for k,v in fields.items()}
    y=means['relative']
    table=[]
    for i in np.argsort(-y):
        lo,hi=np.percentile(boot[:,i],[2.5,97.5])
        table.append(dict(model=models[i],core_rank=rank(means['core'])[i],core=means['core'][i],
            relative_rank=rank(y)[i],relative=y[i],lo=lo,hi=hi,first_pct=100*np.mean(ranks[:,i]==1),
            **{k:v[i] for k,v in means.items() if k not in ('core','relative')},
            **{k+'_rank':rank(means[k])[i] for k in ('macLeod','buckley')}))
    write_csv(out/'comparison.csv',table)
    pairs=[]
    for i in np.argsort(-y):
        for j in np.argsort(-y):
            if i!=j and (y[i],-i)>(y[j],-j):
                lo,hi=np.percentile(boot[:,i]-boot[:,j],[2.5,97.5])
                pairs.append(dict(a=models[i],b=models[j],gap=y[i]-y[j],lo=lo,hi=hi))
    write_csv(out/'contrasts.csv',pairs)


if __name__=='__main__':
    report(*map(Path,sys.argv[1:]))
