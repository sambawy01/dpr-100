"""Check every completed measurement against the source inventory and cached beat evidence."""
import json
import math
import sys
from collections import Counter
from pathlib import Path
import numpy as np
from .rhythm import timing
from .score import scores


def check(cache,raw):
    inventory=json.loads(Path('pilot/v23-162.json').read_text())
    problems=[]
    matched=0
    flags=Counter()
    for d in inventory:
        sha=d['sha256']
        p=raw/(sha+'.json')
        if not p.exists():
            continue
        r=json.loads(p.read_text())
        if sha!=r['sha256'] or abs(r['duration']-d['duration_sec'])>.2:
            problems.append((sha,'identity/duration'))
        with np.load(cache/(sha+'.npz')) as data:
            remeasured=timing(data['logits'],data['mel'].astype('f'))
        if any(r[k]!=v for k,v in remeasured.items()):
            problems.append((sha,'stale clock'))
        if set(r['transform'])!={'up','down','faster','slower'} or not all(
                math.isfinite(x) and x>=0 for x in r['transform'].values()) or not r['cuts']:
            problems.append((sha,'missing edits'))
        if not math.isfinite(sum(scores(r).values())):
            problems.append((sha,'nonfinite score'))
        if r['coverage']<.8:
            flags['low beat coverage']+=1
        if r['meter']<.5:
            flags['uncertain 4/4']+=1
        if r['duration']<110:
            flags['short']+=1
        matched+=1
    print(matched,'checked',flags,problems,flush=True)
    if problems or matched!=162:
        raise ValueError('verification incomplete')


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
