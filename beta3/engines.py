"""Full-song Essentia and independent onset-path extraction."""
import json, sys, subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.signal import correlate
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.fft import rfft
from beta2.replay import jobs, verify

SR=44100


def onset(x):
    # 100 Hz log flux. A frequency neighborhood reduces vibrato responses.
    frames=np.lib.stride_tricks.sliding_window_view(np.pad(x,1024),2048)[::441]
    w=np.hanning(2048).astype('f')
    m=np.concatenate([np.log1p(10*abs(rfft(block*w,axis=1)[:,2:500]))
                      for block in np.array_split(frames,1+len(frames)//512)])
    v=np.r_[0,np.maximum(0,m[1:]-maximum_filter1d(m[:-1],3,axis=1)).mean(1)]
    return v/(uniform_filter1d(v,200)+.002)


def path(v):
    # Global period proposal from autocorrelation, then variable intervals
    # selected by maximizing observed attack support minus a tempo cost.
    x=v-v.mean()
    ac=correlate(x,x,method='fft')[len(x)-1:]
    lags=np.arange(30,101)
    strength=(ac[lags]+.35*ac[2*lags]+.15*ac[3*lags])*np.exp(-.5*(np.log2(lags/50)/.7)**2)
    period=int(lags[np.argmax(strength)])
    delay=np.arange(round(1.45*period),round(.65*period)-1,-1)
    cost=45*np.log(delay/period)**2
    local=np.minimum(5,v/(v.std()+1e-6))
    offset=delay[0]
    values=np.zeros(len(v)+offset)
    prev=np.zeros(len(v),int)
    for i,s in enumerate(local):
        choices=values[i:i+len(delay)]-cost
        j=choices.argmax()
        values[offset+i]=s+choices[j]
        prev[i]=i-delay[j]
    i=len(v)-period+values[-period:].argmax()
    ticks=[]
    while i>=0:
        ticks.append(int(i)/100)
        i=prev[i]
    return ticks[::-1]


def extract(x):
    import essentia.standard as es
    if not np.isfinite(x).all() or len(x)<10*SR or x.std()<1e-7:
        raise ValueError('invalid audio')
    bpm,t,c,_,_=es.RhythmExtractor2013(method='multifeature')(x)
    v=onset(x)
    return dict(seconds=len(x)/SR,multi=t.tolist(),multi_strength=float(c),
                dp=path(v),flux=np.round(v,5).tolist())


def decode(file):
    cmd=['ffmpeg','-nostdin','-v','error','-i',str(file),'-ac','1','-ar','44100','-f','f32le','-']
    return np.frombuffer(subprocess.check_output(cmd),'<f4').copy()


def task(job):
    file,sha,out=job
    verify(file,sha)
    d=extract(decode(file))
    (out/(sha+'.json')).write_text(json.dumps(dict(sha=sha,**d),allow_nan=False))
    return sha


if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        for i,sha in enumerate(pool.map(task,[(p,k,out) for p,k,*_ in jobs(root)])):
            print(i+1,sha,flush=True)
