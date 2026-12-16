"""Unconditioned key and observed four-bar chord sequence. No prompt input."""
from pathlib import Path
import sys,json
from concurrent.futures import ProcessPoolExecutor,as_completed
import numpy as np
from alpha2.separate import SR,N,DT


def chroma(mag):
    # Quadratic peak interpolation. Semi-tone pooling on half-second windows.
    a=mag[:,:185]
    r,k=np.where((a[:,1:-1]>a[:,:-2]) & (a[:,1:-1]>=a[:,2:]) &
                 (a[:,1:-1]>.09*a.max(axis=1,keepdims=True)))
    k+=1
    l,c,h=[np.log(a[r,k+i]+1e-9) for i in (-1,0,1)]
    f=(k+np.clip(.5*(l-h)/np.minimum(l-2*c+h,-1e-7),-.5,.5))*SR/N
    note=69+12*np.log2(f/440)
    use=(f>=64)&(f<1700)
    weights=a[r,k]**.65
    tuning=np.angle((weights[use]*np.exp(2j*np.pi*note[use])).sum())/(2*np.pi)
    idx=(r*DT*2).astype(int)
    pc=np.rint(note-tuning).astype(int)%12
    bins=int(np.ceil(len(a)*DT*2))
    def pool(low,high):
        z=np.zeros((bins,12))
        keep=(f>=low)&(f<high)
        np.add.at(z,(idx[keep],pc[keep]),weights[keep])
        power=z.sum(axis=1)
        return z/np.maximum(power[:,None],1e-8),power
    chrom,power=pool(70,1700)
    bass,_=pool(48,200)
    return chrom,bass,power,float(tuning*100)


def identify(ch,bass):
    profiles=np.array([np.roll(p,n) for n in range(12) for p in [
        [6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88],
        [6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17]]])
    hist=(ch+.25*bass).mean(axis=0)
    if np.std(hist)<1e-9:
        raise ValueError('no tonal evidence')
    corr=np.corrcoef(np.vstack([hist,profiles]))[0,1:]
    return int(corr.argmax()),float(np.ptp(np.sort(corr)[-2:]))


def process(args):
    sha,old,a2,folder,out=args
    with np.load(folder/(sha+'.npz')) as z:
        if z['sha'].item()!=sha:
            raise ValueError(sha)
        v,b=z['stems'].astype('f').transpose(2,0,1)
    ch,bass,power,tuning=chroma(b)
    voiced=np.sqrt(np.sum(v**2,axis=1))
    env=np.array([np.mean(q) for q in np.array_split(voiced,len(ch))])
    active=env>np.percentile(env,95)*.22
    active=np.convolve(active.astype(float),np.ones(4),'same')>=3
    if not active.any():
        intro=outro=None
    else:
        intro=float(np.argmax(active)*.5)
        outro=float(np.argmax(active[::-1])*.5)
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
    result=dict(sha=sha,key=key,margin=margin,tuning=tuning,bar_sec=bar,bars=bars,
                intro=intro,outro=outro,vocal_fraction=float(active.mean()))
    (out/(sha+'.json')).write_text(json.dumps(result,allow_nan=False))
    return sha


if __name__=='__main__':
    folder,out=map(Path,sys.argv[1:3])
    out.mkdir(exist_ok=True,parents=True)
    old=json.loads(Path('alpha/results/measurements.json').read_text())
    a2=json.loads(Path('alpha2/results/measurements.json').read_text())
    with ProcessPoolExecutor(int(sys.argv[3])) as pool:
        jobs=[pool.submit(process,(v['sha256'],old[k],v,folder,out)) for k,v in a2.items()
              if not (out/(v['sha256']+'.json')).exists()]
        for i,f in enumerate(as_completed(jobs)):
            print(i+1,f.result(),flush=True)
