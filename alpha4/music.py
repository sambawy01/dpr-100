"""Alpha 3 chord estimator applied directly to the delivered mix."""
import numpy as np
from alpha3.musical import chroma, identify


def measure(sha, old, a2, b):
    ch,bass,power,tuning=chroma(b)
    key,margin=identify(ch,bass)
    bpm=a2['clock']['bpm']
    bar=240/bpm
    down=np.array(old['downbeat_times'])
    if len(down)<5:
        raise ValueError('missing downbeats')
    # Reset only at observed downbeats. Preserve gaps in inferred bar numbering.
    bar_num=np.r_[0,np.cumsum(np.maximum(1,np.rint(np.diff(down)/bar)).astype(int))]
    t=(np.arange(len(ch))+.5)/2
    bars=[]
    templates=np.array([np.roll(p,n) for n in range(12) for p in [
        [1,0,0,0,.8,0,0,.75,0,0,0,0],[1,0,0,.8,0,0,0,.75,0,0,0,0]]])
    templates/=np.linalg.norm(templates,axis=1,keepdims=True)
    for j,start in enumerate(down):
        eligible=(t>=start)&(t<start+bar*.94)&(power>.05*np.median(power))
        if eligible.sum()<2:
            continue
        vec=ch[eligible].mean(axis=0)
        low=bass[eligible].mean(axis=0)
        fit=.8*(templates@(vec/max(np.linalg.norm(vec),1e-8)))+.2*np.repeat(low/max(low.max(),1e-8),2)
        bars.append([int(bar_num[j]),int(fit.argmax()),(vec/max(vec.max(),1e-8)).round(5).tolist()])
    if len(bars)<5:
        raise ValueError('insufficient chord evidence')
    return dict(sha=sha,key=key,margin=margin,tuning=tuning,bar_sec=bar,bars=bars,
                intro=None,outro=None,vocal_fraction=0.)
