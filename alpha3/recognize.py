"""Blind English transcription on vocal-enhanced audio, with no lyric prompts."""
import sys, subprocess, json
from pathlib import Path
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor,as_completed
import numpy as np
from scipy import signal, fft
from alpha2.separate import verify

HASHES={'config.json':'14b1b421a90349bc551b881461426b561a874049cb9e4c4864f2ca384f6a7cc5',
        'model.bin':'1a5afae06a4db91c975c9a9d78be5cc110ee4ea022ad57d55492e4550e936b2a',
        'tokenizer.json':'929c5252409436dce1b38a75d1abbcb5e132d170d8e324e4e04ed915fa2d22df',
        'vocabulary.txt':'ff77588746d3a2595d32ab5b69ffd7b95ce2441ac57533cb66fc3eb575a115cf'}


def decode(path,sr):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),
                    '-ac','1','-ar',str(sr),'-f','f32le','-']),'<f4')


def enhance(path,masks,sha):
    x=decode(path,11025)
    with np.load(masks/(sha+'.npz')) as z:
        if z['sha'].item()!=sha:
            raise ValueError('mask mismatch')
        v,b=z['stems'][:,:513].astype('f').transpose(2,0,1)
    _,_,spec=signal.stft(x,fs=11025,nperseg=1024,noverlap=768)
    if abs(len(v)-spec.shape[1])>1:
        raise ValueError('time mismatch')
    spec=spec[:,:len(v)]
    mask=v/(v+b+1e-7)
    spec*=.08+.92*mask[:spec.shape[1]].T
    y=signal.istft(spec,fs=11025,nperseg=1024,noverlap=768)[1]
    return signal.resample_poly(y,640,441)


@lru_cache(None)
def model(folder):
    import ctranslate2,tokenizers
    for name,sha in HASHES.items():
        verify(folder/name,sha)
    return (ctranslate2.models.Whisper(str(folder),compute_type='int8',device='cpu',
                   intra_threads=1,inter_threads=1),tokenizers.Tokenizer.from_file(str(folder/'tokenizer.json')))


def mel(x,n):
    # Slaney-normalized triangular bank for Whisper and MusiCNN.
    melmax=15+27*np.log(8)/np.log(6.4)
    m=np.linspace(0,melmax,n+2)
    freqs=np.where(m<15,m*200/3,1000*np.exp((m-15)*np.log(6.4)/27))
    delta=np.diff(freqs)
    ramp=freqs[:,None]-x
    return (np.maximum(0,np.minimum(-ramp[:-2]/delta[:-1,None],ramp[2:]/delta[1:,None]))*
            (2/(freqs[2:]-freqs[:-2]))[:,None]).astype('f')


def logmel(x):
    samples=np.pad(x,(0,480000-len(x)))
    frames=np.lib.stride_tricks.sliding_window_view(np.pad(samples,200,mode='reflect'),400)[::160][:3000]
    power=np.abs(fft.rfft(frames*signal.windows.hann(400,sym=False).astype('f')))**2
    log=np.log10(np.maximum(1e-10,mel(np.arange(201)*40,80)@power.T))
    return np.ascontiguousarray((np.maximum(log,log.max()-8)+4)/4)


def recognize(args):
    import ctranslate2 as ct
    path,sha,masks,folder,out=args
    verify(path,sha)
    engine,tok=model(folder)
    x=enhance(path,masks,sha)
    prompt=[tok.token_to_id(t) for t in ['<|startoftranscript|>','<|notimestamps|>']]
    segments=[]
    for i in range(0,len(x),480000):
        feat=ct.StorageView.from_array(logmel(x[i:i+480000])[None])
        r=engine.generate(feat,[prompt],beam_size=1,max_length=130,
              no_repeat_ngram_size=5,return_no_speech_prob=True,return_scores=True)[0]
        segments.append(dict(start=i/16000,text=tok.decode(r.sequences_ids[0]),
                             no_speech=r.no_speech_prob,score=r.scores[0]))
    (out/(sha+'.json')).write_text(json.dumps(dict(sha=sha,segments=segments)))
    return sha


if __name__=='__main__':
    mixes,masks,folder,out=map(Path,sys.argv[1:5])
    out.mkdir(exist_ok=True,parents=True)
    data=json.loads(Path('pilot/v23-162.json').read_text())
    with ProcessPoolExecutor(int(sys.argv[5])) as pool:
        jobs=[pool.submit(recognize,(mixes/d['file'],d['sha256'],masks,folder,out))
              for d in data if not (out/(d['sha256']+'.json')).exists()]
        for i,f in enumerate(as_completed(jobs)):
            print(i+1,f.result(),flush=True)
