"""Stereo continuity evidence and as-delivered aggregation."""
import numpy as np
from scipy.signal import find_peaks
from alpha5.detect import SR
from alpha4.report import DOMAINS

MS = SR // 1000


def core(parts, exponent=None):
    """Power mean of fractional losses, retaining the seven budget shares."""
    if set(parts) != set(DOMAINS) or not all(0 <= parts[k] <= w for k,w in DOMAINS.items()):
        raise ValueError('invalid pillar')
    if exponent is None:
        return 100 * np.prod([(parts[k]/w)**(w/100) for k,w in DOMAINS.items()])
    loss = sum(w / 100 * (1 - parts[k]/w)**exponent for k,w in DOMAINS.items())
    return 100 * (1 - loss**(1/exponent))


def contrast(a):
    """Find short attenuations shared by total and first-difference energy."""
    if a.ndim != 2 or a.shape[1] != 2 or len(a)<2*SR or not np.isfinite(a).all():
        raise ValueError('invalid stereo audio')
    samples = a[:len(a)//MS*MS]
    def envelope(x):
        return np.mean(x.reshape(-1,2*MS)**2,axis=1,dtype=float)
    power = envelope(samples)
    high = envelope(np.diff(samples,axis=0,prepend=samples[:1]))
    ref = np.percentile(power,95)
    if ref < 1e-12:
        raise ValueError('silent')
    # Two independent spectral views suppress false valleys at bass zero crossings.
    def sums(x):
        return np.r_[0,np.cumsum(x)]
    full,treble = sums(power),sums(high)
    start = np.arange(12,len(power)-105)
    def mean(cs,i,n):
        return (cs[i+n]-cs[i])/n
    # Candidate onset needs a 6 dB fall across the first four milliseconds.
    start = start[mean(full,start,4) < .25*mean(full,start-8,8)]
    best = np.zeros(len(power))
    duration = np.zeros(len(power),dtype=int)
    for w in (4,5,6,8,10,12,16,20,24,30,40,50,60,75,90):
        def depth(cs,floor):
            # Check both abrupt edges and the interior against the weaker shoulder.
            l,r = mean(cs,start-8,8),mean(cs,start+w,8)
            middle = np.maximum.reduce([mean(cs,start,w),mean(cs,start,4),mean(cs,start+w-4,4)])
            return np.minimum(l,r)/np.maximum(middle,floor)
        ratio = np.minimum(depth(full,ref*1e-12),depth(treble,ref*1e-14))
        flank = np.minimum(mean(full,start-8,8),mean(full,start+w,8))
        db = 10*np.log10(np.maximum(ratio,1))
        ok = (flank > ref*.0004) & (db>best[start])
        best[start[ok]],duration[start[ok]] = db[ok],w
    selected = find_peaks(best,height=8,distance=100)[0]
    return [(int(i),int(duration[i]),float(min(80,best[i]))) for i in selected]


def repeated(times):
    # Flag trains of at least four near-equally-spaced events. Keep as diagnostics.
    marked=set()
    for i in range(len(times)-3):
        periods=np.diff(times[i:i+4])
        if np.ptp(periods)<=max(5,.02*np.median(periods)):
            marked.update(range(i,i+4))
    # Polyphonic arrangements interleave events. Look for a recurring phase
    # within a bar or phrase even when other valleys fall between its repeats.
    stamps = np.asarray(times)
    for i,t in enumerate(times):
        for j in range(i+1,len(times)):
            step = times[j]-t
            if step>8000 or t+3*step>times[-1]+12:
                break
            peers = [np.argmin(abs(stamps-(t+n*step))) for n in (2,3)]
            if all(abs(times[k]-t-n*step)<=12 for n,k in zip((2,3),peers)):
                marked.update([i,j,*peers])
    return marked


def continuity(a,narrow):
    candidates=contrast(a)
    masked=repeated([t for t,_,_ in candidates])
    events=[]
    for i,(t,w,d) in enumerate(candidates):
        # Graded risk 8..32 dB, at most one unit per event.
        mass=min(1,(d-8)/24)**2 * min(1,(w/10)**.5)
        events.append(dict(ms=t,width=w,depth=d,train=i in masked,
                           units=0. if i in masked else mass))
    isolated=[int(t) for t in narrow if all(abs(t-u)>90 for u,_,_ in candidates)]
    load=sum(e['units'] for e in events)+.5*len(isolated)
    rate=load*60*SR/len(a)
    return dict(events=events,narrow=isolated,units_per_minute=rate,
                performance=10/(1+rate/6))
