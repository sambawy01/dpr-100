"""Reversible processing trials. No source files are overwritten."""
import sys,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
import numpy as np
from scipy import signal
from alpha.features import read
from alpha2.separate import verify
from alpha2.sources import translation


def db(level):
    return float(20*np.log10(max(float(level),1e-10)))


def physical(x,sr,initial_peak):
    """Render DC, boundary and headroom corrections in memory."""
    x=x.copy()
    dc=x.mean(axis=0,dtype=float)
    remove=bool(max(abs(dc))>.001)
    if remove:
        x=x-dc.astype('f')
    edges=[]
    for a,side in [(x,'in'),(x[::-1],'out')]:
        if abs(a[0]).max()>.01:
            n=round(.005*sr)
            a[:n]*=np.sin(np.linspace(0,np.pi/2,n))[:,None]**2
            edges.append(side)
    peak=initial_peak
    if remove or edges:
        peak=db(max(np.max(np.abs(signal.resample_poly(c,4,1))) for c in x.T))
    # Attenuation commutes with linear interpolation. Leave 0.2 dB margin.
    gain=-.2-peak if peak>0 else 0.
    if gain:
        x*=10**(gain/20)
    return dict(dc_removed=remove,dc_before=db(abs(dc).max()),gain_db=gain,
                edges=edges,peak_after=peak+gain,dc_after=db(abs(x.mean(axis=0,dtype=float)).max()),
                start_after=float(abs(x[0]).max()),end_after=float(abs(x[-1]).max()),
                actions=int(remove)+len(edges)+int(gain!=0))


def side_trials(s,m):
    # In the M/S domain, stereo power is mid power plus side power.
    # Keep the mid intact and simulate band-limited side attenuation.
    trials=[]
    for bands in [2,3]:
        for trim in [3,6,12]:
            after=s.copy()
            after[:,:bands]=m[:,:bands]+(s[:,:bands]-m[:,:bands])*10**(-trim/10)
            energy=float((s-after).sum()/s.sum())
            trials.append(dict(bands=bands,trim=trim,energy_fraction=energy,
                          measured=translation(after,m)))
    return trials


def run(args):
    d,mixes,masks,out,old=args
    sha=d['sha256']
    p=mixes/d['file']
    verify(p,sha)
    x=read(p)
    sr=int(d['sample_rate'])
    if abs(len(x)/sr-old['duration'])>.02 or old['sha256']!=sha:
        raise ValueError('audio mismatch')
    trial=physical(x,sr,old['peak'])
    with np.load(masks/(sha+'.npz')) as cache:
        if cache['sha'].item()!=sha:
            raise ValueError(sha)
        trials=side_trials(cache['stereo'],cache['mono'])
    data=dict(sha=sha,waveform=trial,side=trials)
    (out/(sha+'.json')).write_text(json.dumps(data,allow_nan=False))
    return sha


if __name__=='__main__':
    mixes,masks,out=map(Path,sys.argv[1:4])
    out.mkdir(exist_ok=True,parents=True)
    data=json.loads(Path('pilot/v23-162.json').read_text())
    old=json.loads(Path('alpha2/results/measurements.json').read_text())
    with ProcessPoolExecutor(int(sys.argv[4])) as pool:
        jobs=[pool.submit(run,(d,mixes,masks,out,old[d['id']])) for d in data
              if not (out/(d['sha256']+'.json')).exists()]
        for i,f in enumerate(as_completed(jobs)):
            print(i+1,f.result(),flush=True)
