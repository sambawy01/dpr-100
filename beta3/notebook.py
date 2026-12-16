"""Build a self-contained GPU replay for the new generated audio cases."""
import inspect,json
from pathlib import Path
from alpha import beats
from alpha2 import clock
from alpha2.score import utility
from beta2.adaptive import score
from beta2.replay import fixed
from . import engines,ensemble,stimuli


def build():
    cells=[]
    def cell(code,mode='code'):
        c=dict(cell_type=mode,metadata={},source=code.splitlines(keepends=True))
        if mode=='code':
            c.update(outputs=[],execution_count=None)
        cells.append(c)
    cell("""# DPR-100 Beta 3 • Colab neural GPU verification
Use a GPU runtime. This self-contained lab generates 48 new-protocol recordings locally, downloads two hash-verified ONNX files and runs Beat This! on CUDA. Essentia, spectral flux and final scoring run on CPU. It checks actual GPU kernel placement before exporting. No project recordings or Drive access are needed. Compare the CSV against the new rows of beta3/results/lab.csv by condition.""",'markdown')
    cell("%pip -q install onnxruntime-gpu==1.23.2 essentia==2.1b6.dev1389 six")
    cell("""import torch, onnxruntime as ort, subprocess, hashlib, json, math, csv
import numpy as np
from pathlib import Path
from itertools import combinations
from scipy.signal import correlate,find_peaks
from scipy.fft import rfft
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.io import wavfile
from functools import lru_cache
SR=44100
DT=1024/44100
NAMES=('neural','multi','dp')
assert torch.cuda.is_available() and 'CUDAExecutionProvider' in ort.get_available_providers()
print(torch.cuda.get_device_name(0))
models=Path('models')
models.mkdir(exist_ok=True)
HASHES="""+repr(beats.HASHES)+"""
for name in HASHES:
    url='https://huggingface.co/nilsbc/beat-this-onnx/resolve/0d66b58ee1b3b42ec5e82334949626295f3ed82b/'+name+'.onnx'
    subprocess.run(['curl','-fsSL','--retry','3',url,'-o',str(models/(name+'.onnx'))],check=True)
""")
    cell('''@lru_cache(None)
def session(folder,name):
    p=folder/(name+'.onnx')
    verify(p,HASHES[name])
    options=ort.SessionOptions()
    neural=name=='beat_this_small0'
    options.enable_profiling=neural
    providers=['CUDAExecutionProvider','CPUExecutionProvider'] if neural else ['CPUExecutionProvider']
    net=ort.InferenceSession(str(p),options,providers=providers)
    if neural:
        assert net.get_providers()[0]=='CUDAExecutionProvider'
    return net

'''+ '\n\n'.join(inspect.getsource(f) for f in (
        beats.verify,beats.process,stimuli.render,stimuli.designs,engines.onset,engines.path,
        engines.extract,engines.decode,clock.wrap,clock.peaks,clock.phase_steps,clock.warp,clock.analyze,
        utility,fixed,score,ensemble.pairs,ensemble.f1,ensemble.assess,ensemble.fuse)))
    cell("""rows=[]
for design in designs():
    x,t=render(*design)
    file=Path('probe.wav')
    wavfile.write(file,44100,x)
    process((file,'probe',None,models,Path('.')))
    with np.load('probe.npz') as z:
        nn=find_peaks(z['logits'][0],height=0,distance=12)[0]/50
    d=extract(decode(file))
    r=fuse(nn,d)
    row=dict(zip(['bpm','meter','texture','case'],design))
    row.update(neural_f1=f1(nn,t,.070),consensus_f1=f1(r.pop('events'),t,.070),**r)
    rows.append(row)
profile=Path(session(models,'beat_this_small0').end_profiling())
events=json.loads(profile.read_text())
gpu=sum(e.get('args',{}).get('provider')=='CUDAExecutionProvider' for e in events)
assert gpu>0 and len(rows)==48
print('CUDA kernel records',gpu,'GPU',torch.cuda.get_device_name(0))
with open('gpu-results.csv','w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
print('Accepted',sum(r['timing'] is not None for r in rows),'of 48')
print('Mean neural and consensus F1',np.mean([[r['neural_f1'],r['consensus_f1']] for r in rows],axis=0))""")
    return dict(cells=cells,nbformat=4,nbformat_minor=4,metadata=dict(accelerator='GPU',
        kernelspec=dict(name='python3',display_name='Python 3')))


if __name__=='__main__':
    data=build()
    for c in data['cells'][2:]:
        compile(''.join(c['source']),'cell','exec')
    Path('beta3/GPU_lab.ipynb').write_text(json.dumps(data,indent=1)+'\n')
