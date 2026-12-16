"""Paired end-to-end validation. Keep missed neural events as observed."""
from concurrent.futures import ProcessPoolExecutor
import sys,hashlib,json
from pathlib import Path
import numpy as np
from scipy.signal import find_peaks
from scipy.io import wavfile
from alpha.beats import process
from alpha.report import write_csv
from beta2.lab import cases
from .engines import decode,extract
from .ensemble import fuse,f1,assess
from .stimuli import designs,render


def job(args):
    root,key=args
    if isinstance(key,str):
        path=root/'b2lab'/key
        name,hz=path.stem.split('-')
        cache=root/'b2lab'
        truth=dict(cases(96,120,7))[name]
        if name.startswith('jitter'):
            truth=truth[truth>=0]
        descr=dict(group='legacy',bpm=120,meter=4,texture=hz,case=name)
    else:
        bpm,meter,texture,name=key
        cache=root/'b3lab'
        path=cache/('-'.join(map(str,key))+'.wav')
        x,truth=render(*key)
        wavfile.write(path,44100,x)
        descr=dict(group='new',bpm=bpm,meter=meter,texture=texture,case=name)
    sha=hashlib.sha256(path.read_bytes()).hexdigest()
    if not (cache/(sha+'.npz')).exists():
        process((path,sha,None,root/'models',cache))
    with np.load(cache/(sha+'.npz')) as z:
        neural=find_peaks(z['logits'][0],height=0,distance=12)[0]/50
    d=extract(decode(path))
    r=fuse(neural,d)
    events=r.pop('events')
    streams=[neural,d['multi'],d['dp'],events]
    try:
        old=assess(neural,np.array(d['flux']),d['seconds'])
    except ValueError:
        old=None
    record=dict(**descr,sha=sha,truth=len(truth),**{k+'_f1':f1(t,truth,.07) for k,t in
        zip(['neural','multi','dp','consensus'],streams)},old=old,**r)
    (root/'b3lab'/(sha+'.json')).write_text(json.dumps(dict(neural=neural.tolist(),truth=truth.tolist(),
        consensus=events,multi=d['multi'],dp=d['dp']),allow_nan=False))
    return record


if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    (root/'b3lab').mkdir(exist_ok=True)
    keys=sorted(p.name for p in (root/'b2lab').glob('*.wav'))+list(designs())
    if len(keys)!=76:
        raise ValueError('replay Beta 2 lab first')
    rows=[]
    with ProcessPoolExecutor(2) as pool:
        for row in pool.map(job,[(root,key) for key in keys]):
            rows.append(row)
            print(len(rows),row['case'],flush=True)
    write_csv(out/'lab.csv',rows)
    (out/'lab_events.json').write_text(json.dumps({r['sha']:json.loads((root/'b3lab'/(r['sha']+'.json')).read_text()) for r in rows},allow_nan=False,sort_keys=True))
