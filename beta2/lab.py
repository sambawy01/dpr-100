"""Independent timeline interventions and rendered audio stress tests."""
import json, sys, hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from scipy.io import wavfile
from alpha.beats import process
from alpha.report import write_csv
from alpha2.clock import analyze, pulse, DT
from alpha4.lab import fixture, spectrum, SR
from alpha.rhythm import timing
import numpy as np
from .adaptive import score


def cases(n,bpm,seed):
    k=np.arange(n)
    rng=np.random.default_rng(seed)
    t=k*60/bpm
    shift=(k>=n//2)
    ramp=t*(.94+.06*k/n)
    yield 'fixed',t
    yield 'groove',t+.035*(k%2)
    yield 'ramp',ramp
    yield 'rubato',t+.14*np.sin(2*np.pi*k/48)
    yield 'step',t+.14*shift
    yield 'ramp_step',ramp+.14*shift
    yield 'gap',t+4*60/bpm*shift
    yield 'gap_step',t+(4*60/bpm+.14)*shift
    for scale in (10,30,55):
        yield 'jitter'+str(scale),t+rng.uniform(-1,1,n)*scale*.001


def trial(t):
    duration=t[-1]+.5
    flux=np.zeros(int(duration/DT)+1)
    flux[np.rint(t/DT).astype(int)]=1
    c=analyze(t,t[::4],flux,duration)
    return score(t,c)


def audio(job):
    root,case,t,hz=job
    a=fixture(hz,'loop')
    # Reposition the loop timeline by continuous interpolation between beats.
    # Pitch follows speed in this playback experiment.
    positions=np.interp(np.arange(round((t[-1]+.5)*SR))/SR,np.r_[t,t[-1]+.5],np.arange(97)*SR/2)
    x=np.column_stack([np.interp(positions,np.arange(len(a)),v) for v in a.T]).astype('f')
    cache=root/'b2lab'
    path=cache/f'{case}-{hz}.wav'
    wavfile.write(path,SR,x)
    sha=hashlib.sha256(path.read_bytes()).hexdigest()
    if not (cache/(sha+'.npz')).exists():
        process((path,sha,None,root/'models',cache))
    with np.load(cache/(sha+'.npz')) as z:
        r=timing(z['logits'],z['mel'].astype('f'))
    c=analyze(r['beat_times'],r['downbeat_times'],pulse(spectrum(x)),len(x)/SR)
    return dict(case=case,hz=hz,beats=len(r['beat_times']),**score(r['beat_times'],c))


if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    (root/'b2lab').mkdir(exist_ok=True)
    jobs=[(root,name,t,hz) for hz in (352,440,389,487) for name,t in cases(96,120,7)
          if name in ('fixed','groove','ramp','rubato','step','ramp_step','jitter55')]
    with ProcessPoolExecutor(2) as pool:
        write_csv(out/'audio.csv',list(pool.map(audio,jobs)))
    rows=[]
    for bpm in (80,100,120,140,160):
        for n in (96,192,320):
            for name,t in cases(n,bpm,n+bpm):
                for quant in (0,20):
                    observed=np.round(t*50)/50 if quant else t
                    rows.append(dict(bpm=bpm,n=n,case=name,frame_ms=quant,**trial(observed)))
    write_csv(out/'synthetic.csv',rows)
    rows=[]
    for d in json.loads(Path('pilot/v23-162.json').read_text()):
        v=json.loads((root/'b2raw'/(d['sha256']+'.json')).read_text())
        t=np.array(v['times'])
        for shift in (0,.14):
            x=t+shift*(np.arange(len(t))>=len(t)//2)
            rows.append(dict(track=d['id'],shift=shift,**trial(x)))
    write_csv(out/'perturbed.csv',rows)
