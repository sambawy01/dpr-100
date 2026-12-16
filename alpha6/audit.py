"""Independent summaries of ceiling, control matching and contribution to rank."""
from pathlib import Path
import sys
import numpy as np
from alpha4.audit import read
from alpha.report import rank, write_csv
from alpha4.report import DOMAINS


def audit(out):
    challenge=read(out/'challenge.csv')
    if len(challenge)!=3240:
        raise ValueError('missing challenge data')
    checks=[]
    for group in sorted({(r['block'],r['depth']) for r in challenge}):
        rows=[r for r in challenge if (r['block'],r['depth'])==group]
        if len({(r['track'],r['ms']) for r in rows})!=648:
            raise ValueError('unbalanced cuts')
        for width in ('all','5','10','20','50'):
            subset=[r for r in rows if width=='all' or r['ms']==width]
            checks.append(dict(block=group[0],depth=group[1],width=width,n=len(subset),
                **{k:sum(int(r[k]) for r in subset) for k in
                   ('alpha5','alpha6','charged','original_alpha5','original_alpha6','original_charged')}))
    write_csv(out/'localization.csv',checks)
    tracks=read(out/'tracks.csv')
    if len({r['track'] for r in tracks})!=162:
        raise ValueError('inventory mismatch')
    summary=[]
    for k in ['core5','delivered5','additive6','core6','old_continuity',*DOMAINS]:
        x=np.array([float(r[k]) for r in tracks])
        cap=DOMAINS.get(k,10 if k=='old_continuity' else 100)
        summary.append(dict(metric=k,cap=cap,mean=x.mean(),median=np.median(x),
                       exact=int(sum(x==cap)),display=int(sum(np.round(x,2)==cap)),
                       within_one_percent=int(sum(x>=cap*.99)),at_least_90pct=int(sum(x>=cap*.90))))
    write_csv(out/'distribution.csv',summary)
    models=sorted({r['model'] for r in tracks})
    table=[]
    for skip,w in DOMAINS.items():
        means=[]
        for m in models:
            losses=[sum(v*(1-float(r[k])/v)**2 for k,v in DOMAINS.items() if k!=skip)
                    for r in tracks if r['model']==m]
            means.append(100*(1-np.sqrt(np.array(losses)/(100-w)).mean()))
        for m,score,place in zip(models,means,rank(np.array(means))):
            table.append(dict(omit=skip,model=m,score=score,rank=place))
    write_csv(out/'omit.csv',table)


if __name__=='__main__':
    audit(Path(sys.argv[1]))
