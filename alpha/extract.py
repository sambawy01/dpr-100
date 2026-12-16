from concurrent.futures import ProcessPoolExecutor
import json
import sys
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
from .beats import inputs
from .features import read, physical, tonal, transformations, RATE
from .rhythm import timing, form, edits


def measure(args):
    path,sha,sr,cache,out=args
    with np.load(cache/(sha+'.npz')) as z:
        mel=z['mel'].astype('f')
        r=timing(z['logits'],mel)
    a=read(path)
    if abs(len(a)/sr-len(mel)/50)>.1:
        raise ValueError('duration mismatch')
    raw=physical(a,sr)
    x=resample_poly((a[:,0]+a[:,1])*.5,RATE,sr)
    del a
    ch,ton=tonal(x)
    values=dict(sha256=sha,**r,**raw,**ton,**form(mel,ch,r['bpm']),
                **edits(x,r),transform=transformations(x))
    (out/(sha+'.json')).write_text(json.dumps(values,allow_nan=False))
    return sha


if __name__=='__main__':
    mixes,cache,out=map(Path,sys.argv[1:4])
    out.mkdir(exist_ok=True,parents=True)
    todo=[(*a,cache,out) for a in inputs(mixes) if (cache/(a[1]+'.npz')).exists()
          and not (out/(a[1]+'.json')).exists()]
    with ProcessPoolExecutor(int(sys.argv[4])) as pool:
        for i,sha in enumerate(pool.map(measure,todo)):
            print(i,sha[:8],flush=True)
