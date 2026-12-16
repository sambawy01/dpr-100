"""Full-timeline 2.048-second patches, with the last patch aligned to the end."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from functools import lru_cache
import sys,json
import numpy as np
from scipy import fft
from alpha2.separate import verify
from .recognize import decode,mel


@lru_cache(None)
def models(folder):
    import onnxruntime as ort
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=1
    for line in Path('alpha3/tag-models.sha256').read_text().splitlines():
        digest,file=line.split()
        verify(folder/file,digest)
    def load(name):
        return ort.InferenceSession(str(folder/(name+'.onnx')),opts,providers=['CPUExecutionProvider'])
    encoder=load('discogs-effnet-bsdynamic-1')
    heads={}
    for name in ('gender','mtg_jamendo_instrument','mtg_jamendo_genre'):
        base=name+'-discogs-effnet-1'
        heads[name]=load(base),json.loads((folder/(base+'.json')).read_text())['classes']
    return encoder,heads


def predict(args):
    path,sha,folder,out=args
    verify(path,sha)
    encoder,heads=models(folder)
    x=decode(path,16000)
    frames=np.lib.stride_tricks.sliding_window_view(np.pad(x,256),512)[::256]
    power=np.abs(fft.rfft(frames*np.hanning(512).astype('f')))**2
    features=np.log10(1+10000*(power@mel(np.arange(257)*16000/512,96).T))
    starts=np.unique(np.r_[np.arange(0,len(features)-127,128),len(features)-128])
    batch=np.stack([features[i:i+128] for i in starts])
    emb=np.concatenate([encoder.run(['embeddings'],{'melspectrogram':batch[i:i+16]})[0]
                        for i in range(0,len(batch),16)])
    result=dict(sha=sha,times=((starts+64)*.016).tolist())
    for name,(model,labels) in heads.items():
        values=model.run(None,{'embeddings':emb})[0]
        result[name]=dict(zip(labels,values.mean(0).tolist(),strict=True))
        if name=='mtg_jamendo_instrument':
            result['percussion']=values[:,[labels.index(k) for k in ('drums','percussion','drummachine')]].max(1).tolist()
    (out/(sha+'.json')).write_text(json.dumps(result,allow_nan=False))
    return sha


if __name__=='__main__':
    mixes,folder,out=map(Path,sys.argv[1:4])
    out.mkdir(exist_ok=True,parents=True)
    data=json.loads(Path('pilot/v23-162.json').read_text())
    with ProcessPoolExecutor(int(sys.argv[4])) as pool:
        jobs=[pool.submit(predict,(mixes/d['file'],d['sha256'],folder,out))
              for d in data if not (out/(d['sha256']+'.json')).exists()]
        for i,f in enumerate(as_completed(jobs)):
            print(i+1,f.result(),flush=True)
