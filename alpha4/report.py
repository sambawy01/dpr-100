"""Matched, same-budget separator audit with an independently locked baseline."""
import csv
import json
import sys
from pathlib import Path
import numpy as np
from alpha.report import rank, write_csv, resample
from alpha2.separate import verify
from alpha3.controls import evaluate, REF, CAPS
from alpha3.core import best, calibration
from alpha3.report import DOMAINS

BUDGET=sum(CAPS.values())-6


def frozen():
    for line in Path('alpha4/baseline.sha256').read_text().splitlines():
        sha,name=line.split(maxsplit=1)
        verify(Path(name),sha)


def load(path):
    return json.loads(Path(path).read_text())


def common(row):
    # Remove source-dependent bookends (4) and voice occupancy (2) on both sides.
    parts={k:float(row[k]) for k in CAPS}
    parts['arrangement']=6*float(row['ordered_cues'])+5*float(row['percussion_dip'])
    parts['vocal']=3*float(row['voice_match'])
    return sum(parts.values())*100/BUDGET


def panel(root):
    frozen()
    inv=load('pilot/v23-162.json')
    old=load('alpha/results/measurements.json')
    a2=load('alpha2/results/measurements.json')
    with open('alpha3/results/tracks.csv') as f:
        baseline={x['track']:x for x in csv.DictReader(f)}
    if len(inv)!=162 or len(set(x['sha256'] for x in inv))!=162:
        raise ValueError('inventory')
    unit,_=calibration()
    rows,alternatives,detail=[],[],{}
    for d in inv:
        key,sha=d['id'],d['sha256']
        g,m,t=key.split('__')
        prev=baseline[key]
        record,asr,tags,trials=[load(root/name/(sha+'.json'))
                              for name in ('direct4','words4','tags3','repair3')]
        if any(x['sha']!=sha for x in (record,asr,tags,trials,record['notes'])):
            raise ValueError(key)
        raw=a2[key]
        orig=old[key]
        if any(x['sha256']!=sha for x in (raw,orig)):
            raise ValueError(key)
        chunks=asr['segments']
        if (not chunks or [s['start'] for s in chunks]!=[30*i for i in range(len(chunks))]
                or not -.02<raw['duration']-chunks[-1]['start']<=30.02):
            raise ValueError('transcription coverage '+key)
        prior,_=best(raw,orig['beat_times'],trials,unit)
        if abs(sum(prior.values())-float(prev['alpha3']))>1e-7:
            raise ValueError('baseline drift '+key)
        r={k:raw[k] for k in ('duration','signal','translation','peak','dc','transforms','cuts')}
        r.update(record['raw'])
        parts,plan=best(r,orig['beat_times'],trials,unit)
        parts['structure']=parts.pop('arrangement')
        if any(not 0<=parts[k]<=v for k,v in DOMAINS.items()):
            raise ValueError('Core range '+key)
        outcomes={}
        for brief in REF:
            v,diag=evaluate(brief,r,orig,record['notes'],tags,asr)
            outcome=sum(v.values())*100/BUDGET
            if abs(outcome-common({**v,**diag}))>1e-8:
                raise ValueError('control coverage')
            outcomes[brief]=outcome
            alternatives.append(dict(track=key,test_brief=brief,matched=int(brief==g),c4=outcome,**v))
            if brief==g:
                components,info=v,diag
        delta={k+'_change':parts[k]-float(prev[k]) for k in DOMAINS}
        rows.append(dict(track=key,model=m,brief=g,take=t,core3=float(prev['alpha3']),
            core4=sum(parts.values()),c3=float(prev['dpr_c']),matched3=common(prev),c4=outcomes[g],
            **parts,**components,**delta,**info,
            key_changed=int(info['estimated_key']!=int(prev['estimated_key'])),
            support_changed=int(raw['clock']['pulse_support']!=r['clock']['pulse_support']),
            uncertain=int(r['clock']['uncertain']),**plan['steps']))
        detail[key]=dict(**record,plan=plan,asr_chunks=len(asr['segments']))
    return sorted(rows,key=lambda r:(r['model'],r['brief'],r['take'])),alternatives,detail


def summary(rows,out):
    models=sorted(set(r['model'] for r in rows))
    if len(models)!=9 or [r['track'] for r in rows]!=[
        f'{g}__{m}__t{i}' for m in models for g in sorted(REF) for i in range(1,4)]:
        raise ValueError('unbalanced')
    def cube(k):
        return np.asarray([r[k] for r in rows]).reshape(9,6,3)
    def mean(k):
        return cube(k).mean(axis=(1,2))
    fields=['core3','core4','c3','matched3','c4']
    table=[]
    for i in np.argsort(-mean('core4')):
        table.append(dict(model=models[i],**{k:round(mean(k)[i],3) for k in fields},
            **{k+'_rank':rank(mean(k))[i] for k in fields},
            **{k:round(mean(k)[i],3) for k in ('harmony_change','performance_change','timing_change','structure_change')},
            **{k:int(cube(k)[i].sum()) for k in ('key_changed','support_changed','uncertain')},
            control_coverage_effect=round(mean('matched3')[i]-mean('c3')[i],3),
            control_input_effect=round(mean('c4')[i]-mean('matched3')[i],3)))
    write_csv(out/'comparison.csv',table)
    intervals=[]
    for k,previous in [('core4','core3'),('c4','c3')]:
        draws=resample(cube(k))
        previous_draws=resample(cube(previous))
        for i,m in enumerate(models):
            for j in range(i+1):
                b=previous if i==j else models[j]
                diff=draws[:,i]-(previous_draws[:,i] if i==j else draws[:,j])
                lo,hi=np.percentile(diff,[2.5,97.5])
                intervals.append(dict(endpoint=k,model=m,minus=b,
                    gap=mean(k)[i]-(mean(previous)[i] if i==j else mean(k)[j]),lo=lo,hi=hi))
    write_csv(out/'contrasts.csv',intervals)


if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    out.mkdir(parents=True,exist_ok=True)
    rows,alternatives,detail=panel(root)
    summary(rows,out)
    write_csv(out/'tracks.csv',rows)
    write_csv(out/'cross_brief.csv',alternatives)
    (out/'evidence.json').write_text(json.dumps(detail,allow_nan=False,sort_keys=True)+'\n')
