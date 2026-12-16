"""Reconcile the panel before exposing model ranking. Two separate endpoints."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from alpha.report import write_csv,rank,resample
from alpha2.score import WEIGHTS,scores

DOMAINS={("structure" if k=="arrangement" else k):w for k,w in WEIGHTS.items()}
from .core import calibration,best
from .controls import CAPS,REF,evaluate


def load(path):
    return json.loads(Path(path).read_text())


def score_panel(root,division_file=None):
    unit,fixtures=calibration()
    mode=load(division_file) if division_file else {}
    base=load('alpha/results/measurements.json')
    a2=load('alpha2/results/measurements.json')
    inventory=load('pilot/v23-162.json')
    prior={r['track']:r for r in csv.DictReader(Path('alpha2/results/tracks.csv').read_text().splitlines())}
    if len(inventory)!=162 or len({x['sha256'] for x in inventory})!=162:
        raise ValueError('invalid panel')
    rows=[]
    details={}
    controls=[]
    for d in inventory:
        sha,key=d['sha256'],d['id']
        old,r=base[key],a2[key]
        trials,notes,tags,asr=[load(root/k/(sha+'.json')) for k in ['repair3','chords3','tags3','words3']]
        if (not all(x['sha']==sha for x in [trials,notes,tags,asr])
                or old['sha256']!=sha or r['sha256']!=sha or len(trials['side'])!=6
                or abs(tags['times'][-1]+1.024-r['duration'])>.05
                or not 0<r['duration']-asr['segments'][-1]['start']<=30.1
                or trials['waveform']['peak_after']>.001):
            raise ValueError(key)
        original=scores(r)
        if abs(sum(original.values())-float(prior[key]['alpha2']))>1e-6:
            raise ValueError('prior mismatch')
        options=[best(r,old['beat_times'],trials,unit*x) for x in (.5,1,2)]
        parts,plan=options[1]
        alts=[sum(z.values()) for z,p in options]
        if not (alts[0]+1e-7>=alts[1]>=alts[2]-1e-7>=sum(original.values())-2e-7):
            raise ValueError('action monotonicity')
        g,m,t=key.split('__')
        checks={brief:evaluate(brief,r,old,notes,tags,asr) for brief in REF}
        c,diag=checks[g]
        totals={name:sum(check[0].values()) for name,check in checks.items()}
        unrelated=[v for k,v in totals.items() if k!=g]
        for name,(v,_) in checks.items():
            controls.append(dict(track=key,test_brief=name,matched=int(name==g),dpr_c=totals[name],**v))
        division=mode.get(key,'unknown')
        if division not in ('text','maximum','unknown'):
            raise ValueError(division)
        parts["structure"]=parts.pop("arrangement")
        rows.append(dict(track=key,model=m,genre=g,take=t,division=division,alpha2=sum(original.values()),
            alpha3=alts[1],cheap=alts[0],expensive=alts[2],
            waveform_only=sum(original.values())+parts['structure']-original['arrangement']+parts['signal']-original['signal'],
            **parts,**plan['steps'],dpr_c=totals[g],**c,**diag,
            other_mean=np.mean(unrelated),best_match=int(totals[g]>max(unrelated)),
            short=int(r['duration']<110),uncertain=int(r['clock']['uncertain'])))
        details[key]=dict(sha=sha,plan=plan,side_trials=trials['side'],notes=notes,tags=tags,
                          asr_chunks=len(asr['segments']),control=diag)
    rows.sort(key=lambda d:(d['model'],d['genre'],d['take']))
    return rows,details,controls,fixtures


def summarize(rows,out):
    models=sorted(set(d['model'] for d in rows))
    genres=sorted(REF)
    if [r['track'] for r in rows]!=[f'{m1}__{m}__t{t}' for m in models for m1 in genres for t in (1,2,3)]:
        raise ValueError('unbalanced panel')
    def cube(k):
        return np.array([r[k] for r in rows]).reshape(len(models),6,3)
    def avg(k):
        return cube(k).mean(axis=(1,2))
    def table(label,entries):
        write_csv(out/(label+'.csv'),[dict(scenario=k,**dict(zip(models,np.round(v,4))))
                                      for k,v in entries.items()])
    out.mkdir(exist_ok=True,parents=True)
    write_csv(out/'tracks.csv',rows)
    for outcome,caps in [('alpha3',DOMAINS),('dpr_c',CAPS)]:
        y=avg(outcome)
        boot=resample(cube(outcome))
        by=cube(outcome).mean(axis=2).T
        loo=(6*y-by)/5
        report=[]
        for i in np.argsort(-y):
            ci=np.percentile(boot[:,i],[2.5,97.5])
            report.append(dict(model=models[i],rank=rank(y)[i],mean=round(y[i],2),lo=round(ci[0],2),
                hi=round(ci[1],2),first_pct=round(np.mean(rank(boot)[:,i]==1)*100,1),
                loo_best=rank(loo)[:,i].min(),loo_worst=rank(loo)[:,i].max(),
                **{k:round(avg(k)[i],3) for k in caps}))
        write_csv(out/(outcome+'.csv'),report)
        table(outcome+'_brief',dict(zip(genres,by)))
        contrasts=[]
        for i,m in enumerate(models):
            for j in range(i):
                lo,hi=np.percentile(boot[:,i]-boot[:,j],[2.5,97.5])
                contrasts.append(dict(a=m,b=models[j],gap=y[i]-y[j],lo=lo,hi=hi))
        write_csv(out/(outcome+'_contrasts.csv'),contrasts)
        table(outcome+'_omit',{k:(y-avg(k))*100/(100-cap) for k,cap in caps.items()})
    sensitivity={k:avg(k) for k in ['alpha2','alpha3','cheap','expensive','waveform_only','dpr_c']}
    for label,skip in [('no_text',['lyrics','arrangement']),
                       ('no_tags',['style','vocal','arrangement']),
                       ('no_key',['chords','key']),
                       ('hard_controls',['chords','key','lyrics','arrangement','style','vocal'])]:
        sensitivity[label]=sum(avg(k) for k in CAPS if k not in skip)*100/sum(CAPS[k] for k in CAPS if k not in skip)
    table('sensitivity',sensitivity)
    summary=[]
    for i in np.argsort(-avg('alpha3')):
        summary.append(dict(model=models[i],
            **{k:round(avg(k)[i],2) for k in ['alpha2','alpha3','dpr_c']},
            **{k+'_rank':rank(avg(k))[i] for k in ['alpha2','alpha3','dpr_c']},
            **{k+'_n':int(np.sum(cube(k)[i]>0)) for k in ['wave','warp','side','bpm_hit','key_hit','short','uncertain','best_match']},
            lift_vs_wrong_brief=round(avg('dpr_c')[i]-avg('other_mean')[i],2)))
    write_csv(out/'comparison.csv',summary)
    print((out/'comparison.csv').read_text())


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('root',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--modes',type=Path)
    args=parser.parse_args()
    rows,details,controls,fixtures=score_panel(args.root,args.modes)
    summarize(rows,args.out)
    for mode in ('text','maximum'):
        subset=[x for x in rows if x['division']==mode]
        if subset:
            summarize(subset,args.out/mode)
    write_csv(args.out/'cross_brief.csv',controls)
    write_csv(args.out/'calibration.csv',fixtures)
    (args.out/'evidence.json').write_text(json.dumps(details,sort_keys=True,allow_nan=False)+'\n')
