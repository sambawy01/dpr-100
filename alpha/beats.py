"""Full timeline inference with Beat This! small0, 50 frames per second."""
from pathlib import Path
import subprocess, hashlib, json, sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
import onnxruntime as ort

HASHES = {'beat_this_small0':'53fda6e96afae7f44d898fa5f020272eda967a92839306bf7a3d0898fb8a0d9a',
          'logmel':'f5afa499f5a42b05ea89a214561170cd4b76f92d67d3227f7c9833e8d79bbb43'}


def verify(path, expected):
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != expected:
            raise ValueError(f'hash mismatch {path}')


def inputs(folder):
    data = json.loads(Path('pilot/v23-162.json').read_text())
    if len(set(d['sha256'] for d in data)) != 162 or len(data)!=162:
        raise ValueError('expected 162 unique tracks')
    for d in data:
        p = folder/d['file']
        verify(p,d['sha256'])
        yield p, d['sha256'], int(d['sample_rate'])


@lru_cache(None)
def session(folder,name):
    p = folder/(name+'.onnx')
    verify(p,HASHES[name])
    opt = ort.SessionOptions()
    opt.intra_op_num_threads = 1
    return ort.InferenceSession(str(p), opt, providers=['CPUExecutionProvider'])


def process(args):
    path, sha, _, models, out = args
    dst = out/(sha+'.npz')
    audio = np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(path),
                           '-ac','1','-ar','22050','-f','f32le','-']),'<f4')
    mel = session(models,'logmel').run(None,{'audio':audio[None]})[0]
    net = session(models,'beat_this_small0')
    parts = []
    for i in range(0,len(mel),1200):
        start = max(0,min(i-150,len(mel)-1500))
        y = np.vstack(net.run(None,{'mel':mel[None,start:start+1500]}))
        parts.append(y[:,i-start:i-start+1200])
    logits = np.hstack(parts)
    if logits.shape != (2,len(mel)) or not np.isfinite(logits).all():
        raise ValueError(sha)
    np.savez(dst,logits=logits,mel=mel.astype('f2'))
    return sha


if __name__=='__main__':
    mixes, models, out = map(Path,sys.argv[1:])
    out.mkdir(exist_ok=True,parents=True)
    with ProcessPoolExecutor(4) as pool:
        for i,sha in enumerate(pool.map(process, [(*a,models,out) for a in inputs(mixes)])):
            if i%10==0: print(i+1,sha[:8],flush=True)
