"""Analyze completed blinded forms. Never substitute missing labels."""
from collections import Counter, defaultdict
import json
import sys
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from alpha4.audit import read


def audit(key,ids):
    if len(key)!=540 or len({r['code'] for r in key})!=540:
        raise ValueError('key size or duplicate alias')
    counts=Counter()
    for i in range(1,10):
        group=[r for r in key if r['panel']==f'P{i:02}']
        if [int(r['order']) for r in group]!=list(range(1,61)):
            raise ValueError('bad assignment')
        first={}
        seen=set()
        for r in group:
            t=r['track']
            if t not in ids or int(r['repeat'])!=int(t in first) or t in seen:
                raise ValueError('unmatched repeat')
            if t in first:
                if int(r['order'])-first[t]<12:
                    raise ValueError('repeat too close')
                seen.add(t)
            else:
                first[t]=int(r['order'])
                counts[t]+=1
        if len(first)!=54 or len({t.rsplit('__',1)[0] for t in first})!=54:
            raise ValueError('unbalanced rater')
    if counts!={t:3 for t in ids}:
        raise ValueError('unbalanced panel')


def reliability(x):
    # Equal number of independent ratings on each item. Squared distances.
    total=x.var(ddof=1)
    return float(1-x.var(axis=1,ddof=1).mean()/total) if total else None


def correlation(x,y):
    if np.ptp(x)==0 or np.ptp(y)==0:
        return None
    return float(spearmanr(x,y).statistic)


def analyze(folder,tracks):
    key=read(folder/'PRIVATE.csv')
    audit(key,set(tracks))
    forms={}
    for panel in sorted({r['panel'] for r in key}):
        rows=read(folder/panel/'ratings.csv')
        if [(r['code'],r['order']) for r in rows]!=[(r['code'],r['order']) for r in key if r['panel']==panel]:
            raise ValueError('unexpected form '+panel)
        forms.update({r['code']:r for r in rows})
    ratings=defaultdict(list)
    first={}
    repeats=[]
    for r in key:
        form=forms[r['code']]
        fields=['ready','repair_seconds','unfinished','recognized']
        if not any(form[k].strip() for k in fields):
            continue
        a,t,u,g=[int(form[k]) for k in fields]
        if a not in range(1,6) or not 0<=t<=300 or u not in (0,1) or g not in (0,1) or (u and t!=300):
            raise ValueError('invalid judgment '+r['code'])
        k=(r['panel'],r['track'])
        if int(r['repeat']):
            if k in first:
                repeats.append(abs(a-first[k]))
        else:
            ratings[r['track']].append([a,t,u,g])
            first[k]=a
    result=dict(primary_received=len(first),primary_target=486,paired_repeats=len(repeats),repeat_target=54)
    if len(first)!=486 or len(repeats)!=54:
        return dict(status='pending',**result)
    x=np.array([tracks[t] for t in tracks])
    z=np.array([ratings[t] for t in tracks])
    y=np.median(z[:,:,0],axis=1)
    b=np.array([t.split('__')[0] for t in tracks])
    return dict(status='forms complete, verify producer eligibility separately',**result,
                readiness_rho=correlation(x,y),interval_alpha=reliability(z[:,:,0]),
                within_brief={k:correlation(x[b==k],y[b==k]) for k in sorted(set(b))},
                capped_repair_rho=correlation(x,np.median(z[:,:,1],axis=1)),
                unfinished=int(z[:,:,2].sum()),recognized=int(z[:,:,3].sum()),
                repeat_exact=float(np.mean(np.array(repeats)==0)),repeat_mae=float(np.mean(repeats)))


if __name__=='__main__':
    tracks={r['track']:float(r['core7']) for r in read(Path('alpha7/results/tracks.csv'))}
    print(json.dumps(analyze(Path(sys.argv[1]),tracks),indent=2,allow_nan=False))
