"""Compare paired fixed and adaptive scores on the same reference titles."""
import json, sys
from pathlib import Path
import numpy as np
from alpha.report import rank, write_csv, resample
from alpha4.audit import read
from alpha4.report import DOMAINS, REF
from alpha6.core import core
from beta1.report import compare, bootstrap
from .replay import verify
from .adaptive import score


def report(raw,out):
    for lock in ['beta2/baseline.sha256','beta1/baseline.sha256']:
        for line in Path(lock).read_text().splitlines():
            sha,path=line.split(maxsplit=1)
            verify(Path(path),sha)
    inv={r['id']:r['sha256'] for r in json.loads(Path('pilot/v23-162.json').read_text())}
    evidence={}
    def evaluate(r,sha,identity):
        v=json.loads((raw/(sha+'.json')).read_text())
        evidence[sha]=v
        s=score(v['times'],v['clock'])
        parts={k:float(r[k]) for k in DOMAINS}
        if abs(parts['timing']-s['fixed'])>1e-7 or abs(core(parts)-float(r.get('core7',r.get('core'))))>1e-7:
            raise ValueError(sha)
        def revised(weight):
            return core(dict(parts,timing=parts['timing']+weight*(s['adaptive']-s['fixed'])))
        return dict(**identity,sha=sha,core1=core(parts),core2=revised(1),half=revised(.5),
                    **s,jitter=v['clock']['jitter_ms'],coverage=v['clock']['coverage'])
    refs=[evaluate(r,r['sha256'],dict(artist=r['artist'],title=r['title']))
          for r in read(Path('beta1/results/references.csv'))]
    rows=[evaluate(r,inv[r['track']],dict(track=r['track'],model=r['model'],brief=r['brief'],dpr_c=r['c7']))
          for r in read(Path('alpha7/results/tracks.csv'))]
    models=sorted({r['model'] for r in rows})
    if len(models)!=9 or [r['track'] for r in rows]!=[f'{g}__{m}__t{i}' for m in models
            for g in sorted(REF) for i in range(1,4)] or len({r['sha'] for r in rows+refs})!=201:
        raise ValueError('unbalanced')
    def cube(k):
        return np.array([r[k] for r in rows]).reshape(9,6,3)
    artists=['Kevin MacLeod','Scott Buckley']
    draws={}
    for v in ['1','2']:
        y=cube('core'+v)
        mats=[compare(y,np.array([r['core'+v] for r in refs if r['artist']==a])) for a in artists]
        draws['core'+v]=resample(y)
        draws['ref'+v]=bootstrap(mats)
        for i,r in enumerate(rows):
            r['ref'+v]=np.mean([m.mean(-1).flat[i] for m in mats])
            if v=='2':
                r['macLeod'],r['buckley']=[m.mean(-1).flat[i] for m in mats]
    prior=read(Path('beta1/results/tracks.csv'))
    if any(a['track']!=b['track'] or abs(a['ref1']-float(b['relative']))>1e-7
           for a,b in zip(rows,prior,strict=True)):
        raise ValueError('reference drift')
    (out/'evidence.json').write_text(json.dumps(evidence,sort_keys=True,allow_nan=False,indent=1)+'\n')
    write_csv(out/'tracks.csv',rows)
    write_csv(out/'references.csv',refs)
    means={k:cube(k).mean((1,2)) for k in [*draws,'half','macLeod','buckley','fixed','adaptive']}
    table=[]
    pairs=[]
    for i in np.argsort(-means['core2']):
        entry=dict(model=models[i],changed=int((cube('weight')[i]>0).sum()))
        for k,y in means.items():
            entry[k]=y[i]
            entry[k+'_rank']=rank(y)[i]
        for key in ('core','ref'):
            a,b=key+'1',key+'2'
            entry[key+'_delta']=means[b][i]-means[a][i]
            entry[key+'_lo'],entry[key+'_hi']=np.percentile(draws[b][:,i]-draws[a][:,i],[2.5,97.5])
        table.append(entry)
        for j in np.argsort(-means['core2']):
            if (means['core2'][i],-i)<=(means['core2'][j],-j):
                continue
            item=dict(a=models[i],b=models[j])
            for k in ('core2','ref2'):
                item[k]=means[k][i]-means[k][j]
                item[k+'_lo'],item[k+'_hi']=np.percentile(draws[k][:,i]-draws[k][:,j],[2.5,97.5])
            pairs.append(item)
    write_csv(out/'comparison.csv',table)
    write_csv(out/'contrasts.csv',pairs)


if __name__=='__main__':
    report(*map(Path,sys.argv[1:]))
