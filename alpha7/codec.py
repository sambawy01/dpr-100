"""Check a failure mechanism that synthetic post-decode zeros cannot cover."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import numpy as np
from alpha4.report import load
from alpha.report import write_csv
from .challenge import scan, hits, SR, MS


def roundtrip(x):
    with TemporaryDirectory() as folder:
        mp3=str(Path(folder)/'test.mp3')
        cmd=['ffmpeg','-nostdin','-v','error','-threads','1']
        subprocess.run(cmd+['-ar',str(SR),'-ac','2','-f','f32le','-i','-',
                            '-ar','44100','-codec:a','libmp3lame','-b:a','192k',mp3],
                       input=x.astype('<f4').tobytes(),check=True)
        buf=subprocess.check_output(cmd+['-i',mp3,'-ar',str(SR),'-ac','2','-f','f32le','-'])
    y=np.frombuffer(buf,'<f4').reshape(-1,2)
    if abs(len(x)-len(y))>2:
        raise ValueError('length mismatch')
    return y


def trial(args):
    root,r=args
    x=np.load(root/'replay7'/(r['sha256']+'.npy'),mmap_mode='r')[20*SR:28*SR]
    cuts=[(1000,5),(3000,10),(5000,20),(7000,50)]
    y=x.copy()
    for t,w in cuts:
        y[t*MS:(t+w)*MS]=0
    data=roundtrip(np.concatenate([x,np.zeros((SR,2),'f'),y]))
    first=scan(data[:8*SR])
    after=scan(data[9*SR:17*SR])
    return [dict(track=r['id'],ms=w,**{k:hits(v,t) for k,v in after.items()},
                 **{'original_'+k:hits(v,t) for k,v in first.items()}) for t,w in cuts]


if __name__=='__main__':
    root,out=map(Path,sys.argv[1:])
    with ProcessPoolExecutor(3) as pool:
        rows=[]
        for i,block in enumerate(pool.map(trial,[(root,r) for r in load('pilot/v23-162.json')])):
            rows.extend(block)
            print(i+1,flush=True)
    write_csv(out/'codec.csv',rows)
