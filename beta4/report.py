"""Reconcile against the frozen baseline before replacing any timing value."""
import json,sys
from pathlib import Path
import numpy as np
from alpha.report import write_csv,rank,resample
from alpha4.audit import read
from alpha4.report import DOMAINS
from alpha6.core import core
from alpha2.clock import analyze,DT
from beta2.adaptive import score
from beta2.replay import verify
from beta1.report import compare
from beta4.grid import resolve

def run(raw,folder,out):
    for ver in [4,3,2,1]:
        for line in Path(f'beta{ver}/baseline.sha256').read_text().splitlines():
            sha,name=line.split(maxsplit=1)
            verify(Path(name),sha)
    pulse=json.loads(Path('beta3/results/events.json').read_text())
    neural=json.loads(Path('beta2/results/evidence.json').read_text())
    tracks={r['track']:r for r in read(Path('alpha7/results/tracks.csv'))}
    refs={r['sha256']:r for r in read(Path('beta1/results/references.csv'))}
    events={}
    def one(r):
        s=r['sha']
        data=json.loads((raw/(s+'.json')).read_text())
        low,p=np.load(folder/(s+'.npy'))
        seconds=data['seconds']
        if s in events or data['sha']!=s or abs(len(p)/100-seconds)>.1:
            raise ValueError(s)
        t,d,b=resolve(pulse[s]['consensus'],low,p,neural[s]['down'])
        anchors=b.pop('anchors')
        events[s]=dict(beats=t.tolist(),downbeats=anchors)
        parts=tracks[r['track']] if 'track' in r else refs[s]
        parts={k:float(parts[k]) for k in DOMAINS}
        old=float(r['timing'] or r['beta2_timing'])
        y=float(r['provisional'])
        if abs(core(dict(parts,timing=old))-y)>1e-8:
            raise ValueError('baseline')
        value=None
        if r['timing'] and d['phase']!='conflict' and len(t)>=24:
            z=np.interp(np.arange(0,seconds,DT)*100,np.arange(len(data['flux'])),data['flux'])
            c=analyze(t,anchors,z,seconds)
            value=score(t,c)['adaptive']
        new=y if value is None else core(dict(parts,timing=value))
        info={k:r[k] for k in ['track','model','brief','dpr_c','artist','title','sha','confidence'] if k in r}
        return dict(**info,**d,**b,anchor_count=len(anchors),timing3=old,timing4=value,
                    fallback=int(value is None),beta3=y,beta4=new,delta=new-y)
    rows,titles=[[one(r) for r in read(Path('beta3/results')/name)] for name in ['tracks.csv','references.csv']]
    if len(events)!=201 or len(rows)!=162 or set(events)!=set(pulse):
        raise ValueError('inventory')
    (out/'events.json').write_text(json.dumps(events,allow_nan=False,sort_keys=True))
    models=sorted({r['model'] for r in rows})
    briefs=sorted({r['brief'] for r in rows})
    if [r['track'] for r in rows]!=[f'{g}__{m}__t{i}' for m in models for g in briefs for i in range(1,4)]:
        raise ValueError('panel')
    for r in rows:
        r['reference_win']=np.mean([np.mean(compare(np.array(r['beta4']),np.array(
            [x['beta4'] for x in titles if x['artist']==a]))) for a in sorted({x['artist'] for x in titles})])
    write_csv(out/'tracks.csv',rows)
    write_csv(out/'references.csv',titles)
    cube=lambda k: np.array([r[k] for r in rows]).reshape(9,6,3)
    x,y=cube('beta3'),cube('beta4')
    a,b=x.mean((1,2)),y.mean((1,2))
    samples=resample(y)
    order=np.argsort(-b)
    write_csv(out/'comparison.csv',[dict(model=models[i],rank3=rank(a)[i],rank4=rank(b)[i],beta3=a[i],
        beta4=b[i],delta=b[i]-a[i],fallback=cube('fallback')[i].sum(),shifted=(cube('phase')[i]=='shifted').sum(),
        bars=(cube('anchor_count')[i]>0).sum(),reference_win=cube('reference_win')[i].mean()) for i in order])
    write_csv(out/'contrasts.csv',[dict(first=models[i],second=models[j],gap=b[i]-b[j],
        lo=np.percentile(samples[:,i]-samples[:,j],2.5),hi=np.percentile(samples[:,i]-samples[:,j],97.5))
        for k,i in enumerate(order) for j in order[k+1:]])

if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
