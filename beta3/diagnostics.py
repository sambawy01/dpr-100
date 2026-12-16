"""Validation summaries and one-engine corruption controls."""
import json,sys
from pathlib import Path
import numpy as np
from alpha.report import write_csv
from alpha4.audit import read
from .ensemble import fuse,f1,NAMES


def summarize(out):
    rows=read(out/'lab.csv')
    summary=[]
    for group in ('legacy','new','all'):
        sample=[r for r in rows if r['group']==group or group=='all']
        for status in ('all','high','moderate','abstain'):
            part=[r for r in sample if status=='all' or r['confidence']==status]
            if not part:
                continue
            summary.append(dict(group=group,confidence=status,n=len(part),
                **{k:np.mean([float(r[k]) for r in part]) for k in
                   ('neural_f1','multi_f1','dp_f1','consensus_f1')},
                below_80=sum(float(r['consensus_f1'])<.8 for r in part)))
    write_csv(out/'validation.csv',summary)
    lookup={(r['group'],r['bpm'],r['meter'],r['texture'],r['case']):r for r in rows}
    effects=[]
    for key,r in lookup.items():
        if r['case']!='fixed':
            continue
        step=lookup[key[:-1]+('step',)]
        delta=float(step['timing'])-float(r['timing']) if r['timing'] and step['timing'] else None
        effects.append(dict(group=key[0],bpm=key[1],meter=key[2],texture=key[3],
                            fixed=r['timing'],step=step['timing'],delta=delta))
    write_csv(out/'steps.csv',effects)


def stress(raw,out):
    # Timestamp perturbations test robustness to a *single* tracker failure.
    # Audio stays fixed. The original consensus is a comparator, not truth.
    base=json.loads(Path('beta2/results/evidence.json').read_text())
    rows=[]
    for r in read(out/'tracks.csv'):
        sha=r['sha']
        d=json.loads((raw/(sha+'.json')).read_text())
        streams=dict(neural=base[sha]['times'],multi=d['multi'],dp=d['dp'])
        clean=fuse(streams['neural'],d)
        for name in NAMES:
            t=np.asarray(streams[name])
            for fault,x in [('half',t[::2]),('offset',t[t+.14<d['seconds']]+.14)]:
                w=dict(streams)
                w[name]=x
                a=fuse(w['neural'],dict(d,multi=w['multi'],dp=w['dp']))
                delta=None
                if a['timing'] is not None and clean['timing'] is not None:
                    delta=a['timing']-clean['timing']
                rows.append(dict(track=r['track'],engine=name,fault=fault,before=clean['confidence'],
                    after=a['confidence'],affected_pair=int(name in a['pair'].split('+')),
                    agreement=f1(clean['events'],a['events']),timing_delta=delta))
    write_csv(out/'stress.csv',rows)


if __name__=='__main__':
    raw,out=map(Path,sys.argv[1:])
    summarize(out)
    stress(raw,out)
