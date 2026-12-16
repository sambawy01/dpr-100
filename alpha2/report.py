"""Paired comparison to the archived Alpha 1 pilot. No controls enter Core."""
from pathlib import Path
import csv
import json
import sys
import numpy as np
from alpha.report import resample,rank,write_csv
from alpha2.score import scores,WEIGHTS
from dpr100 import parse_key_string
from suite_prompts import GENRE_SUITE


def summarize(raw,out):
    inv=json.loads(Path('pilot/v23-162.json').read_text())
    with Path('alpha/results/tracks.csv').open() as f:
        prior={r['track']:r for r in csv.DictReader(f)}
    rows=[]
    details={}
    prompts={g['id']:g for g in GENRE_SUITE}
    def slot(d):
        genre,model,take=d['id'].split('__')
        return model,genre,take
    for d in sorted(inv,key=slot):
        sha=d['sha256']
        key=d['id']
        item=json.loads((raw/(sha+'.json')).read_text())
        if sha!=item['sha256'] or abs(d['duration_sec']-item['duration'])>.2:
            raise ValueError(key)
        if not all(np.isfinite(list(item['transforms'].values()))) or len(item['transforms'])!=4:
            raise ValueError('transform evidence')
        parts=scores(item)
        g,m,t=key.split('__')
        ref=prompts[g]
        root,minor=parse_key_string(ref['key'])
        clock=item['clock']
        details[key]=item
        rows.append(dict(track=key,model=m,genre=g,take=t,alpha1=float(prior[key]['alpha']),
                    alpha2=sum(parts.values()),**parts,uncertain=int(clock['uncertain']),
                    short=int(item['duration']<110),clock_bpm=clock['bpm'],
                    bpm_hit=int(abs(clock['bpm']/ref['bpm']-1)<=.015),
                    key_hit=int(item['key_index_confidence'][0]==2*root+int(minor)),
                    duration_error=abs(item['duration']-ref['duration_sec'])))
    models=sorted({x['model'] for x in rows})
    briefs=sorted(prompts)
    if (len(details)!=162 or len({x['sha256'] for x in details.values()})!=162
            or [x['track'] for x in rows]!=[f'{g}__{m}__t{t}' for m in models
                for g in briefs for t in (1,2,3)] or set(prior)!=set(details)):
        raise ValueError('require full matched panel')
    def cube(k):
        return np.array([x[k] for x in rows]).reshape(9,6,3)
    def means(k):
        return cube(k).mean(axis=(1,2))
    prev,y=means('alpha1'),means('alpha2')
    boot=resample(cube('alpha2'))
    ranks=rank(boot)
    by=cube('alpha2').mean(axis=2).T
    loo=(6*y-by)/5
    drop={k:100*(y-means(k))/(100-v) for k,v in WEIGHTS.items()}
    drop['harmony_and_performance']=100*(y-means('harmony')-means('performance'))/75
    drop['clock_related']=100*(y-means('timing')-means('arrangement')-means('editing'))/52
    report=[]
    for i in np.argsort(-y):
        lo,hi=np.percentile(boot[:,i],[2.5,97.5])
        report.append(dict(model=models[i],a1=round(prev[i],2),rank1=rank(prev)[i],
                    a2=round(y[i],2),rank2=rank(y)[i],move=rank(prev)[i]-rank(y)[i],
                    lo=round(lo,2),hi=round(hi,2),first_pct=round(100*np.mean(ranks[:,i]==1),1),
                    brief_wins=sum(rank(by)[:,i]==1),loo_best=min(rank(loo)[:,i]),loo_worst=max(rank(loo)[:,i]),
                    uncertain=cube('uncertain')[i].sum(),**{k:round(means(k)[i],3) for k in WEIGHTS}))
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'tracks.csv',rows)
    write_csv(out/'ranking.csv',report)
    controls=[dict(model=m,bpm_hits=cube('bpm_hit')[i].sum(),key_hits=cube('key_hit')[i].sum(),
                   mean_duration_error_s=round(means('duration_error')[i],2)) for i,m in enumerate(models)]
    write_csv(out/'controls.csv',controls)
    changes=[]
    for i,m in enumerate(models):
        deltas={k:means(k)[i]-np.mean([float(prior[row['track']][k]) for row in rows
                                       if row['model']==m]) for k in WEIGHTS}
        if not np.isclose(sum(deltas.values()),y[i]-prev[i]):
            raise ValueError('pillar mismatch')
        changes.append(dict(model=m,**{k:round(v,3) for k,v in deltas.items()}))
    write_csv(out/'changes.csv',changes)
    def scenarios(name,items):
        write_csv(out/(name+'.csv'),[dict(scenario=label,**dict(zip(models,np.round(vals,4))))
                                      for label,vals in items])
    scenarios('brief',zip(briefs,by))
    scenarios('omit_brief',zip(briefs,loo))
    scenarios('omit_pillar',drop.items())
    old_form=np.array([float(prior[x['track']]['arrangement']) for x in rows]).reshape(9,6,3)
    scenarios('replace_a1_structure_only',[('new_structure',
              prev+means('arrangement')-old_form.mean(axis=(1,2)))])
    # Sensitivity only. Remove specific point deductions, no audio processing.
    sensitivity=[]
    for m in models:
        observations=[details[x['track']] for x in rows if x['model']==m]
        actual=[x['alpha2'] for x in rows if x['model']==m]
        dc=[]
        trim=[]
        for x in observations:
            signal=scores(x)['signal']
            dc.append(scores(dict(x,dc=-300))['signal']-signal)
            trim.append(scores(dict(x,peak=-1))['signal']-signal)
        sensitivity.append(dict(model=m,dc_penalty=np.mean(dc),peak_penalty=np.mean(trim),
                                without_dc=np.mean(actual)+np.mean(dc),
                                without_both=np.mean(actual)+np.mean(dc)+np.mean(trim)))
    write_csv(out/'signal_sensitivity.csv',sensitivity)
    subsets=[]
    for col in ['short','uncertain']:
        for m in models:
            groups=[[x['alpha2'] for x in rows if x['model']==m and x['genre']==g and not x[col]] for g in briefs]
            subsets.append(dict(exclude=col,model=m,n=sum(map(len,groups)),
                                score=np.mean([np.mean(group) for group in groups]) if all(groups) else None))
    write_csv(out/'subsets.csv',subsets)
    contrasts=[]
    for i in range(9):
        for j in range(i):
            lo,hi=np.percentile(boot[:,i]-boot[:,j],[2.5,97.5])
            contrasts.append(dict(a=models[i],b=models[j],gap=y[i]-y[j],lo=lo,hi=hi))
    write_csv(out/'contrasts.csv',contrasts)
    write_csv(out/'ceilings.csv',[dict(pillar=k,a1=sum(float(x[k])>=v-1e-8 for x in prior.values()),
                 a2=int(np.sum(cube(k)>=v-1e-8)),within_one_pct=int(np.sum(cube(k)>=.99*v))) for k,v in WEIGHTS.items()])
    (out/'measurements.json').write_text(json.dumps(details,sort_keys=True,allow_nan=False)+'\n')
    print((out/'ranking.csv').read_text())


if __name__=='__main__':
    summarize(*map(Path,sys.argv[1:]))
