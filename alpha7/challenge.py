"""Paired injection lab. Generation and scoring use independent parameters."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import json
import sys
import numpy as np
from alpha.report import write_csv
from alpha4.audit import read
from alpha5.detect import SR, gaps
from alpha6.challenge import hits
from alpha6.core import MS, continuity as old
from .continuity import continuity


def scan(a):
    narrow=gaps(a)['band_ms']
    output={}
    for v,method in [('a6',old),('a7',continuity)]:
        data=method(a,narrow)
        output[v]=[e['ms'] for e in data['events']]+data['narrow']
        output[v+'_charged']=[e['ms'] for e in data['events'] if e['units']>0]+data['narrow']
    return output


def trial(args):
    root,row=args
    sha=row['sha256']
    audio=np.load(root/(sha+'.npy'),mmap_mode='r')
    rng=np.random.default_rng(int(sha[:12],16))
    results=[]
    for block,begin in [('fixed',30),('randomized',60),('equal_width',15),('single_channel',40)]:
        x=audio[begin*SR:(begin+8)*SR]
        if len(x)!=8*SR:
            raise ValueError(row['id'])
        widths=[5,10,20,50]
        times=np.arange(1000,8000,2000)
        if block in ('randomized','single_channel'):
            times+=rng.integers(-520,521,size=4)
            rng.shuffle(widths)
        if block=='equal_width':
            times=np.arange(750,6750,1500)
            widths=[20]*4
        original=scan(x)
        for db in ([12,18,24,100] if block=='randomized' else [100]):
            a=x.copy()
            for i,(t,w) in enumerate(zip(times,widths)):
                ch=i%2 if block=='single_channel' else slice(None)
                a[t*MS:(t+w)*MS,ch]*=0 if db==100 else 10**(-db/20)
            new=scan(a)
            for t,w in zip(times,widths):
                results.append(dict(track=row['id'],block=block,ms=w,start=t,depth='cut' if db==100 else str(db),
                               **{k:hits(v,t) for k,v in new.items()},
                               **{'original_'+k:hits(v,t) for k,v in original.items()}))
    return results


def summarize(rows):
    lock={(r['track'],r['block'],r['depth'],int(r['start'])):r for r in read(Path('alpha6/results/challenge.csv'))}
    for row in rows:
        if row['block'] in ('fixed','randomized'):
            k=(row['track'],row['block'],row['depth'],int(row['start']))
            r=lock.pop(k)
            if (row['ms'],row['a6'],row['a6_charged'])!=tuple(int(r[f]) for f in ('ms','alpha6','charged')):
                raise ValueError(k)
    if lock:
        raise ValueError('incomplete replay')
    for block,depth in sorted({(r['block'],r['depth']) for r in rows}):
        data=[r for r in rows if r['block']==block and r['depth']==depth]
        if len(data)!=648:
            raise ValueError('unbalanced challenge')
        yield dict(block=block,depth=depth,n=len(data),
                   **{k:sum(r[k] for r in data) for k in list(data[0])[5:]})


if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    inv=json.loads(Path('pilot/v23-162.json').read_text())
    records=[]
    with ProcessPoolExecutor(2) as pool:
        for i,rows in enumerate(pool.map(trial,[(root/'replay7',d) for d in inv])):
            records.extend(rows)
            print(i+1,flush=True)
    write_csv(out/'localization.csv',list(summarize(records)))
    write_csv(out/'challenge.csv',records)
