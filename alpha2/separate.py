"""Full-length two-source spectral masks. Inputs are original hash-verified mixes."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
from scipy.fft import rfft
from scipy.signal.windows import hann

SR, N, HOP = 44100, 4096, 1024
DT = HOP/SR
NETS = {'vocals':'6e9721864c0c1a6d86eaae92de71637b2daeb3df769c9c536053b46be8dd10aa',
        'backing':'53a96a0d1520b45b8f3cc53262e3725defb686fc3a17490932f050721f4583f1'}
BANDS = [25,60,120,250,500,1000,2000,4000,8000,12000,16000]


def verify(path,sha):
    with path.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=sha:
            raise ValueError(f'checksum mismatch {path}')


@lru_cache(None)
def net(folder,name):
    import onnxruntime as ort
    p=folder/(name+'.onnx')
    verify(p,NETS[name])
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=1
    return ort.InferenceSession(str(p),opt,providers=['CPUExecutionProvider'])


def spectral(a,models):
    frames=np.lib.stride_tricks.sliding_window_view(np.pad(a,((N//2,N//2),(0,0))),N,axis=0)[::HOP]
    window=hann(N,sym=False).astype('f')
    edges=np.rint(np.array(BANDS)*N/SR).astype(int)
    for i in range(0,len(frames),512):
        block=frames[i:i+512]
        spec=rfft(block*window,axis=-1)
        mag=np.abs(spec)
        stereo=np.mean(mag**2,axis=1)
        mono=abs(spec.mean(axis=1))**2
        def band(x):
            return np.add.reduceat(x,edges,axis=1)[:,:-1]
        x=np.zeros((2,1,512,1024),dtype='f')
        x[:,0,:len(block)]=mag[:,:,:1024].transpose(1,0,2)
        v,b=[net(models,name).run(None,{'x':x})[0][:,0,:len(block),:560]**2
             for name in NETS]
        mask=(v+5e-11)/(v+b+1e-10)
        a0=x[:,0,:len(block),:560]
        stems=np.stack([(a0*mask).mean(0),(a0*(1-mask)).mean(0)],axis=-1)
        if not np.all(np.isfinite(stems)):
            raise ValueError('nonfinite source estimates')
        yield stems.astype('f2'),band(stereo),band(mono)


def process(args):
    mix,sha,models,out=args
    verify(mix,sha)
    a=np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(mix),
                  '-ar',str(SR),'-ac','2','-f','f32le','-']),'<f4').reshape(-1,2)
    stems,stereo,mono=map(np.concatenate,zip(*spectral(a,models)))
    temp=out/(sha+'.partial.npz')
    np.savez(temp,stems=stems,stereo=stereo,mono=mono,samples=len(a),sha=sha)
    temp.replace(out/(sha+'.npz'))
    return sha


if __name__=='__main__':
    mixes,models,out=map(Path,sys.argv[1:4])
    out.mkdir(parents=True,exist_ok=True)
    data=json.loads(Path('pilot/v23-162.json').read_text())
    with ProcessPoolExecutor(int(sys.argv[4])) as pool:
        jobs=[pool.submit(process,(mixes/d['file'],d['sha256'],models,out))
              for d in data if not (out/(d['sha256']+'.npz')).exists()]
        for i,f in enumerate(as_completed(jobs)):
            print(i+1,f.result(),flush=True)
