"""Exploratory replacement of the neural timing engine, conditional on independent support."""
import json,sys
from pathlib import Path
import numpy as np
from alpha.report import write_csv,rank,resample
from alpha4.audit import read
from alpha4.report import DOMAINS
from alpha6.core import core
from alpha2.clock import analyze,DT
from beta2.adaptive import score
from beta3.ensemble import fuse,f1
from beta4.grid import resolve
from .probes import examples

def index(events,expected):
    if not events or events[0]['kind']!='gpu' or events[-1]!=dict(kind='done',count=201):
        raise ValueError('missing GPU evidence or incomplete result')
    rows=[r for r in events if r['kind']=='record']
    if len(rows)!=201 or set(r['sha'] for r in rows)!=expected:
        raise ValueError('input coverage')
    return {r['sha']:r for r in rows}

def one(row,d,low,p,parts,base,old):
    if abs(d['seconds']-base['seconds'])>.1 or len(d['stem_rms'])!=6:
        raise ValueError('incomplete recording')
    for k in ['independent','independent_down','large','down','drums']:
        a=np.asarray(d[k])
        if not np.isfinite(a).all() or np.any(np.diff(a)<=0) or np.any((a<0)|(a>d['seconds']+.1)):
            raise ValueError(k)
    raw=fuse(d['large'],base)
    beats,phase,bars=resolve(raw['events'],low,p,d['down'])
    anchors=bars['anchors']
    neural=f1(d['large'],d['independent'],.07)
    cross=f1(beats,d['independent'],.07)
    reason='accepted'
    if raw['timing'] is None or len(beats)<24:
        reason='ensemble_abstention'
    elif phase['phase']=='conflict':
        reason='conflict'
    elif min(neural,cross,f1(beats,d['large'],.07))<.70:
        reason='disagreement'
    timing=None
    if reason=='accepted':
        z=np.interp(np.arange(0,base['seconds'],DT)*100,np.arange(len(base['flux'])),base['flux'])
        c=analyze(beats,anchors,z,base['seconds'])
        timing=score(beats,c)['adaptive']
    before=float(row['beta4'])
    original={k:float(parts[k]) for k in DOMAINS}
    if abs(core(dict(original,timing=float(row['timing4'] or row['timing3'])))-before)>1e-7:
        raise ValueError('baseline mismatch')
    after=before if timing is None else core(dict(original,timing=timing))
    return dict(sha=row['sha'],id=row.get('track',row.get('title')),model=row.get('model',row.get('artist')),
        beta4=before,gpu=after,delta=after-before,reason=reason,timing=timing,phase=phase['phase'],
        neural_agreement=neural,independent_support=cross,previous_grid_f1=f1(old['beats'],beats,.07),
        drum_f1=f1(d['drums'],beats,.07),bar_count=len(anchors),bar_agreement=f1(anchors,d['independent_down'],.07),
        voiced=d['voiced_fraction'],pitch_step=d['pitch_step_p90'],novelty_peak=max(d['novelty'],default=None))

def run(folder):
    src=Path('beta4/results')
    mixes,refs=[read(src/name) for name in ('tracks.csv','references.csv')]
    events=[json.loads(line) for line in (folder/'events.jsonl').read_text().splitlines()]
    records=index(events,{r['sha'] for r in mixes+refs})
    probes={r['label']:r for r in events if r['kind']=='probe'}
    lab=[]
    for label,_,t,b in examples():
        r=probes[label]
        lab.append(dict(label=label,large=f1(t,r['large'],.07),independent=f1(t,r['independent'],.07),
            down=f1(b,r['down'],.07),independent_down=f1(b,r['independent_down'],.07)))
    write_csv(folder/'lab.csv',lab)
    old=json.loads((src/'events.json').read_text())
    parts={r['track']:r for r in read(Path('alpha7/results/tracks.csv'))}
    parts.update({r['sha256']:r for r in read(Path('beta1/results/references.csv'))})
    for name,rows in [('references',refs),('tracks',mixes)]:
        results=[]
        for row in rows:
            s=row['sha']
            base=json.loads(Path('../b3raw/'+s+'.json').read_text())
            assert base['sha']==s
            results.append(one(row,records[s],*np.load('../b4raw/'+s+'.npy'),parts[row.get('track',s)],base,old[s]))
        write_csv(folder/(name+'.csv'),results)
    models=sorted({r['model'] for r in mixes})
    assert [r['model'] for r in results]==[m for m in models for _ in range(18)]
    cube=lambda key:np.array([r[key] for r in results]).reshape(9,6,3)
    a,b=cube('beta4'),cube('gpu')
    x,y=a.mean((1,2)),b.mean((1,2))
    ci=np.percentile(resample(b-a),[2.5,97.5],axis=0)
    write_csv(folder/'comparison.csv',[dict(model=models[i],before=rank(x)[i],after=rank(y)[i],
        beta4=x[i],gpu=y[i],delta=y[i]-x[i],lo=ci[0,i],hi=ci[1,i],
        accepted=(cube('reason')[i]=='accepted').sum()) for i in np.argsort(-y)])

if __name__=='__main__':
    run(Path(sys.argv[1]))
