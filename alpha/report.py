"""Create the first model-linked table only after all 162 files have been scored."""
import csv
import json
from pathlib import Path
import sys
import numpy as np
from .score import scores, WEIGHTS


def rank(x):
    # 1-based competition ranks. Tie on two displayed decimals.
    x=np.round(x,2)
    return np.sum(x[...,None,:]>x[..., :,None],axis=-1)+1


def write_csv(path,rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def resample(cube, n=10000):
    # Pair by brief, then independently resample takes for each model.
    rng=np.random.default_rng(31001)
    m,g,t=cube.shape
    briefs=rng.integers(g,size=(n,1,g,1))
    takes=rng.integers(t,size=(n,m,g,t))
    return cube[np.arange(m)[None,:,None,None],briefs,takes].mean(axis=(2,3))


def build(raw,out):
    inventory=json.loads(Path('pilot/v23-162.json').read_text())
    records={}
    details={}
    for d in inventory:
        sha=d['sha256']
        r=json.loads((raw/(sha+'.json')).read_text())
        if r['sha256']!=sha or abs(r['duration']-d['duration_sec'])>.2:
            raise ValueError(d['id'])
        parts=scores(r)
        g,m,t=d['id'].split('__')
        row=dict(track=d['id'],model=m,genre=g,take=t,legacy=d['legacy_score'],
                 alpha=sum(parts.values()),**parts)
        if (m,g,t) in records:
            raise ValueError('duplicate slot')
        records[m,g,t]=row
        details[d['id']]=r
    models=sorted(set(m for m,g,t in records))
    genres=sorted(set(g for m,g,t in records))
    if (len(records),len(models),len(genres),len(details))!=(162,9,6,162):
        raise ValueError('incomplete run')
    rows=[records[m,g,t] for m in models for g in genres for t in ['t1','t2','t3']]
    def array(key):
        return np.array([r[key] for r in rows]).reshape(9,6,3)
    cube=array('alpha')
    avg=cube.mean(axis=(1,2))
    legacy=array('legacy').mean(axis=(1,2))
    bygenre=cube.mean(axis=2).T
    leave=(6*avg-bygenre)/5
    drop=np.stack([(avg-array(k).mean(axis=(1,2)))*100/(100-v) for k,v in WEIGHTS.items()])
    boot=resample(cube)
    brank=rank(boot)
    summary=[]
    for i in np.argsort(-avg):
        a,b=np.percentile(boot[:,i],[2.5,97.5])
        summary.append(dict(model=models[i],legacy=round(legacy[i],2),old_rank=rank(legacy)[i],
               alpha=round(avg[i],2),new_rank=rank(avg)[i],
               sd=round(cube[i].std(ddof=1),2),boot_lo=round(a,2),boot_hi=round(b,2),
               first_pct=round(100*np.mean(brank[:,i]==1),1),
               best_loo=rank(leave)[:,i].min(),worst_loo=rank(leave)[:,i].max(),
               wins=(rank(bygenre)[:,i]==1).sum(),
               **{k:round(array(k)[i].mean(),3) for k in WEIGHTS}))
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'tracks.csv',rows)
    write_csv(out/'ranking.csv',summary)
    for name,labels,vals in [('by_brief',genres,bygenre),('exclude_brief',genres,leave),
                              ('exclude_pillar',list(WEIGHTS),drop)]:
        write_csv(out/(name+'.csv'),[dict(scenario=lab,**dict(zip(models,np.round(v,3))))
                                    for lab,v in zip(labels,vals)])
    # Diagnostic subsets retain equal brief weights when each cell is represented.
    filtered=[]
    for label,keep in [
        ('>=110s',lambda d:d['duration']>=110),
        ('clock evidence',lambda d:d['coverage']>=.8 and d['meter']>=.5)]:
        for m in models:
            groups=[[r['alpha'] for r in rows if r['model']==m and r['genre']==g
                     and keep(details[r['track']])] for g in genres]
            value=np.mean([np.mean(group) for group in groups]) if all(groups) else None
            filtered.append(dict(scenario=label,model=m,kept=sum(map(len,groups)),alpha=value))
    write_csv(out/'subsets.csv',filtered)
    comparisons=[]
    for i in range(len(models)):
        for j in range(i):
            delta=boot[:,i]-boot[:,j]
            lo,hi=np.percentile(delta,[2.5,97.5])
            comparisons.append(dict(a=models[i],b=models[j],gap=avg[i]-avg[j],low=lo,high=hi))
    write_csv(out/'contrasts.csv',comparisons)
    (out/'measurements.json').write_text(json.dumps(details,sort_keys=True,allow_nan=False)+'\n')
    print((out/'ranking.csv').read_text())


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
