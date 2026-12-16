"""Join new full-song evidence with frozen A1 measurements by audio hash."""
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
import numpy as np
from .separate import verify,SR,HOP
from .clock import analyze,pulse
from .sources import translation,instability,interruptions,control_key
from alpha.features import read


def faults(a,sr):
    # Single-sample excursions with immediate recovery, above both a local
    # derivative threshold and -32 dBFS. Retain candidates, not artistic labels.
    scale=sr//100
    detected=[]
    for c in a.T:
        d=np.diff(c)
        n=len(d)//scale
        z=d[:n*scale].reshape(n,scale)
        rms=np.sqrt(np.mean(z*z,axis=1))
        v=np.flatnonzero(abs(d[1:n*scale])>max(.025,np.percentile(rms,90)*3))+1
        ok=(d[v-1]*d[v]<0)&(abs(d[v-1]+d[v])<.15*abs(d[v]))
        v=v[ok]
        v=v[abs(d[v])>9*rms[v//scale]]
        detected.extend(v.tolist())
    events=np.unique(np.array(detected)/sr)
    events=events[np.diff(events,prepend=-1)>.001]
    # File endpoints are an edit risk if truncation exposes a large sample step.
    # A natural tail to silence incurs zero cost irrespective of intro/outro length.
    start,end=[float(abs(a[i]).max()) for i in [0,-1]]
    return dict(impulses_s=np.round(events,5).tolist(),start=start,end=end)


def cuts(a,sr,times):
    # Compare physical crossfade cancellation against local power, excluding
    # incompatible levels. No cost for an intentional musical dynamic change.
    n=int(.03*sr)
    angle=np.linspace(0,np.pi/2,n)[:,None]
    trials=[]
    for length in (4,8,16):
        for t,u in zip(times[:-length],times[length:]):
            for start,stop in ((t,u),(u,t)):
                i,j=int(sr*start),int(sr*stop)
                if min(i,j)<n or max(i,j)+n>=len(a):
                    continue
                left=a[i-n//2:i-n//2+n]*np.cos(angle)
                right=a[j-n//2:j-n//2+n]*np.sin(angle)
                p,q=np.sum(left**2),np.sum(right**2)
                if min(p,q)<1e-6 or max(p,q)>16*min(p,q):
                    continue
                ratio=np.sum((left+right)**2)/(p+q)
                trials.append(-10*np.log10(max(1e-8,ratio)))
    if len(trials)<6:
        raise ValueError('insufficient comparable joins')
    return dict(count=len(trials),loss_db=float(max(0,np.percentile(trials,90))))


def extract(args):
    file,sr,sha,old,tmp,out=args
    verify(file,sha)
    with np.load(tmp/(sha+'.npz')) as z:
        if z['sha'].item()!=sha:
            raise ValueError(sha)
        v,b=z['stems'].astype('f').transpose(2,0,1)
        seconds=int(z['samples'])/SR
        if abs(len(v)*HOP/SR-seconds)>.025 or abs(seconds-old['duration'])>.05:
            raise ValueError('duration mismatch')
        mix=translation(z['stereo'],z['mono'])
    a=read(file)
    clock=analyze(old['beat_times'],old['downbeat_times'],pulse(b),seconds)
    joins=cuts(a,sr,old['downbeat_times'])
    data=dict(sha256=sha,duration=seconds,clock=clock,translation=mix,
              harmony=instability(b),voice=interruptions(v,v+b),band=interruptions(b,v+b),
              signal=faults(a,sr),cuts=joins,key_index_confidence=control_key(b),
              peak=old['true_peak'],dc=old['dc_db'],transforms=old['transform'])
    (out/(sha+'.json')).write_text(json.dumps(data,allow_nan=False))
    return sha


def tasks(mixes,tmp,out):
    data=json.loads(Path('pilot/v23-162.json').read_text())
    old=json.loads(Path('alpha/results/measurements.json').read_text())
    cache={x['sha256']:{k:x[k] for k in ['beat_times','downbeat_times','duration',
                                         'true_peak','dc_db','transform']} for x in old.values()}
    for d in data:
        sha=d['sha256']
        if (tmp/(sha+'.npz')).exists() and not (out/(sha+'.json')).exists():
            yield mixes/d['file'],int(d['sample_rate']),sha,cache[sha],tmp,out


if __name__=='__main__':
    mixes,tmp,out=map(Path,sys.argv[1:4])
    out.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(int(sys.argv[4])) as pool:
        futures=[pool.submit(extract,a) for a in tasks(mixes,tmp,out)]
        for i,job in enumerate(as_completed(futures)):
            print(i+1,job.result(),flush=True)
