"""Rebuild timing evidence on all original mixes and both reference libraries."""
import json, subprocess, sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from alpha.rhythm import timing
from alpha2.clock import pulse, analyze
from alpha4.extract import spectrum, SR, verify
from alpha2.score import utility
from alpha4.audit import read


def fixed(c):
    return (9*utility(c['grid_p90'],90,12)+6*utility(c['grid_p50'],45,6)
            +5*utility(c['jitter_ms'],40,12))


def extract(job):
    path,sha,cache,locked=job
    verify(path,sha)
    with np.load(cache/(sha+'.npz')) as z:
        r=timing(z['logits'],z['mel'].astype('f'))
    a=np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),
        '-ar',str(SR),'-ac','2','-f','f32le','-']),'<f4').reshape(-1,2)
    flux=pulse(spectrum(a))
    c=analyze(r['beat_times'],r['downbeat_times'],flux,len(a)/SR)
    if abs(fixed(c)-locked)>1e-7:
        raise ValueError((sha,locked,fixed(c)))
    return sha,dict(times=r['beat_times'],down=r['downbeat_times'],clock=c,seconds=len(a)/SR)


def jobs(root):
    old={r['track']:float(r['timing']) for r in read(Path('alpha7/results/tracks.csv'))}
    for d in json.loads(Path('pilot/v23-162.json').read_text()):
        yield root/'release/mixes'/d['file'],d['sha256'],root/'cache3',old[d['id']]
    old={r['sha256']:float(r['timing']) for r in read(Path('beta1/results/references.csv'))}
    for d in json.loads(Path('beta1/catalog.json').read_text()):
        yield root/'refs'/d['url'].split('/')[-1],d['sha256'],root/'refbeats',old[d['sha256']]


if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        for i,(sha,evidence) in enumerate(pool.map(extract,jobs(root))):
            (out/(sha+'.json')).write_text(json.dumps(evidence,allow_nan=False))
            print(i+1,sha,flush=True)
