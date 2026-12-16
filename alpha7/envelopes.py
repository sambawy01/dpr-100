"""Additional phase-matched fade versus hard-mute stress probes."""
from pathlib import Path
import sys
import numpy as np
from alpha.report import write_csv
from alpha5.detect import SR, gaps
from alpha6.challenge import hits
from .continuity import continuity, MS


def run():
    t=np.arange(10*SR)/SR
    rng=np.random.default_rng(7908)
    noise=.035*rng.normal(size=(len(t),2))
    chord=np.column_stack([.15*np.sin(2*np.pi*f*t) for f in (422.,533.)])
    for bed,x in [('noise',noise),('chord_noise',noise+chord)]:
        for period in (135,190,245,322):
            times=np.arange(period,9900,period)
            phase=t*1000/period
            for kind in ['dry','full_tremolo','regular_mute','irregular_mute']:
                y=x.copy()
                targets=times.copy()
                if kind=='full_tremolo':
                    y*=(.5-.5*np.cos(2*np.pi*phase))[:,None]
                if kind.endswith('mute'):
                    if kind=='irregular_mute':
                        targets+=rng.integers(-14,15,size=len(times))
                    for m in targets:
                        y[m*MS:(m+15)*MS]=0
                y=y.astype('f')
                d=continuity(y,gaps(y)['band_ms'])
                charged=[e['ms'] for e in d['events'] if e['units']>0]+d['narrow']
                yield dict(bed=bed,period_ms=period,case=kind,continuity=d['performance'],
                           candidates=len(d['events']),charged=len(charged),
                           targets=len(targets) if kind.endswith('mute') else 0,
                           matches=sum(hits(charged,s) for s in targets) if kind.endswith('mute') else 0)


if __name__=='__main__':
    write_csv(Path(sys.argv[1])/'envelopes.csv',list(run()))
