"""Ten millisecond power frames from full, verified mixes."""
import subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.signal import butter,sosfilt
from beta2.replay import jobs,verify
from alpha4.audit import read

def frames(x):
    low=sosfilt(butter(3,[35,90],fs=6000,btype='bandpass',output='sos'),x)
    def power(a):
        return (a[:len(a)//60*60].reshape(-1,60)**2).mean(axis=1)
    return np.stack([power(low),power(x)])

def extract(job):
    path,sha,out=job
    verify(path,sha)
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-threads','1','-v','error','-i',str(path),
        '-ar','6000','-ac','1','-f','f32le','-']),'<f4')
    np.save(out/(sha+'.npy'),frames(x))
    return sha

def labfile(root,r):
    legacy=r['group']=='legacy'
    name=r['case']+'-'+r['texture'] if legacy else '-'.join(r[k] for k in ['bpm','meter','texture','case'])
    return root/('b2lab' if legacy else 'b3lab')/(name+'.wav')

if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True)
    items=[(labfile(root,r),r['sha'],out) for r in read(Path('beta3/results/lab.csv'))]
    items.extend((p,s,out) for p,s,*_ in jobs(root))
    with ProcessPoolExecutor(3) as pool:
        for i,s in enumerate(pool.map(extract,items)):
            print(i+1,s,flush=True)
