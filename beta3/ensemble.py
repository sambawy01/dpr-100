"""Consensus from events. No metadata, scores or target tempo enter selection."""
from itertools import combinations
import numpy as np
from scipy.ndimage import maximum_filter1d
from alpha2.clock import analyze, DT
from beta2.adaptive import score

NAMES=('neural','multi','dp')


def pairs(a,b,tol=.055):
    """Ordered, one-to-one matches. Input beat streams have refractory periods."""
    i=j=0
    left=[]
    right=[]
    while i<len(a) and j<len(b):
        if abs(a[i]-b[j])<=tol:
            left.append(i)
            right.append(j)
            i+=1
            j+=1
        elif a[i]<b[j]:
            i+=1
        else:
            j+=1
    return np.array(left,int),np.array(right,int)


def f1(a,b,tol=.055):
    return 2*len(pairs(a,b,tol)[0])/max(1,len(a)+len(b))


def assess(t,flux,seconds):
    # Timing uses no downbeat labels. The other six pillars remain frozen.
    z=np.interp(np.arange(0,seconds,DT)*100,np.arange(len(flux)),flux)
    c=analyze(t,t[::4],z,seconds)
    return score(t,c)['adaptive']


def fuse(neural,d):
    sec=d['seconds']
    v=np.asarray(d['flux'])
    ts=[np.asarray(a,dtype=float) for a in (neural,d['multi'],d['dp'])]
    if (sec<=0 or abs(len(v)-100*sec)>2 or not np.isfinite(v).all()
        or any(not np.isfinite(t).all() or np.any(np.diff(t)<=0) or
               (len(t) and (t[0]<0 or t[-1]>sec+.1)) for t in ts)):
        raise ValueError('invalid tracker data')
    agreement={(i,j):f1(ts[i],ts[j]) for i,j in combinations(range(3),2)}
    i,j=max(agreement,key=agreement.get)
    a,b=ts[i],ts[j]
    l,r=pairs(a,b)
    # Two engines must support every output beat. A third vote is optional.
    center=(a[l]+b[r])/2
    c=ts[3-i-j]
    left,right=pairs(center,c)
    center[left]=np.median([a[l[left]],b[r[left]],c[right]],axis=0)
    thirds=len(left)/max(1,len(center))
    bins=np.linspace(0,sec,max(2,round(sec/8)+1))
    mass=np.histogram(center,bins)[0]
    total=np.histogram(a,bins)[0]+np.histogram(b,bins)[0]
    coverage=float(np.mean((mass>=4)&(2*mass>=.6*total)))
    # Is transient energy at beat positions stronger than at nearby offsets?
    env=maximum_filter1d(v,7)
    idx=np.rint(center*100).astype(int)
    def avg(offset):
        return np.mean(np.minimum(8,env[(idx+offset)%len(v)])) if len(idx) else 0.
    lift=float(avg(0)/max(.01,np.mean([avg(x) for x in (-16,-11,11,16)])))
    best=agreement[i,j]
    support=min(best,coverage,min(1.,max(0.,(lift-1)/.30)))
    valid=len(center)>=24 and support>=.70
    timing=None
    if valid:
        try:
            timing=assess(center,v,sec)
        except ValueError as e:
            if str(e) not in ('no continuous pulse','insufficient beat evidence'):
                raise
    label='abstain' if timing is None else ('high' if support>=.90 and thirds>=.70 else 'moderate')
    return dict(pair=NAMES[i]+'+'+NAMES[j],neural_multi=agreement[0,1],
        neural_dp=agreement[0,2],multi_dp=agreement[1,2],third=thirds,
        coverage=coverage,lift=lift,support=support,confidence=label,
        timing=timing,events=center.tolist())
