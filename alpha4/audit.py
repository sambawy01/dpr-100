"""Post-score analysis. Flags are diagnostic and never revise the weights."""
import csv
from collections import defaultdict
from pathlib import Path
import sys
import numpy as np
from scipy.stats import spearmanr
from alpha.report import write_csv,rank
from .report import DOMAINS,CAPS


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def retrieval(path,total):
    groups=defaultdict(list)
    for row in read(path):
        groups[row['track']].append(row)
    if len(groups)!=162:
        raise ValueError('track count')
    for k in [total,*CAPS]:
        gaps=[]
        for key,group in groups.items():
            if len(group)!=6 or len(set(r['test_brief'] for r in group))!=6:
                raise ValueError(key)
            correct,=[float(r[k]) for r in group if int(r['matched'])]
            gaps.append(correct-max(float(r[k]) for r in group if not int(r['matched'])))
        yield dict(version=('alpha3' if total=='dpr_c' else 'alpha4'),component=k,strict_wins=sum(g>1e-8 for g in gaps),
                   ties_for_best=sum(abs(g)<=1e-8 for g in gaps),n=len(gaps))


def omitted(rows):
    groups=defaultdict(list)
    for row in rows:
        groups[row['model']].append(row)
    for name,cols in [('core4',DOMAINS),('c4',dict(CAPS,arrangement=11,vocal=3))]:
        for skip in [(),*[(k,) for k in cols]]:
            kept=[k for k in cols if k not in skip]
            points=sum(cols[k] for k in kept)
            scores=[]
            for group in groups.values():
                values=[100*sum(float(r[k]) for k in kept)/points for r in group]
                if not skip and not np.allclose(values,[float(r[name]) for r in group],rtol=0,atol=1e-8):
                    raise ValueError('component mismatch')
                scores.append(np.mean(values))
            for m,value,place in zip(groups,scores,rank(np.asarray(scores))):
                yield dict(endpoint=name,removed=skip[0] if skip else 'none',model=m,
                           mean=round(value,5),rank=place)


def validate(out):
    lab=read(out/'defects.csv')
    for k in sorted({r['defect'] for r in lab}):
        g=[r for r in lab if r['defect']==k]
        x,y=([float(r[field]) for r in g] for field in ('dose','reading'))
        yield dict(defect=k,metric=g[0]['metric'],rho=spearmanr(x,y).statistic,
                   first_rise_from_zero=next((d for d,r in zip(x,y) if r>y[0]+1e-6),None),
                   inversions=int(np.sum(np.diff(y)<-1e-6)))


if __name__=='__main__':
    out=Path(sys.argv[1])
    old=Path('alpha3/results/cross_brief.csv')
    write_csv(out/'retrieval.csv',list(retrieval(old,'dpr_c'))+list(retrieval(out/'cross_brief.csv','c4')))
    write_csv(out/'omissions.csv',list(omitted(read(out/'tracks.csv'))))
    write_csv(out/'response.csv',list(validate(out)))
