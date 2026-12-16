"""Colab worker. The launcher appends only public input metadata and synthetic stimuli."""
import base64, hashlib, json, subprocess, sys, zipfile, zlib
from pathlib import Path
import numpy as np
from scipy.signal import find_peaks

def fetch(url,file,digest):
    state.report('Fetching '+file.name[:20])
    if not file.exists() or hashlib.sha256(file.read_bytes()).hexdigest()!=digest:
        tmp=file.with_suffix('.part')
        subprocess.run(['curl','-fsSL','--retry','4','--max-time','900',url,'-o',str(tmp)],check=True)
        tmp.replace(file)
    with file.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(file)

def inventory(assets,mixes,refs,folder):
    for i,(url,digest) in enumerate(assets):
        group=[s for key,s in mixes if key.startswith(url.split('/')[-1][:-4]+'/')]
        if group and all(saved(s) for s in group):continue
        archive=folder/('set%d.zip'%i)
        fetch(url,archive,digest)
        with zipfile.ZipFile(archive) as z:
            for key,sha in mixes:
                if not saved(sha) and key in z.namelist():
                    p=folder/sha
                    data=z.read(key)
                    if hashlib.sha256(data).hexdigest()!=sha:
                        raise ValueError(key)
                    p.write_bytes(data)
                    yield sha,p
    for url,sha in refs:
        if saved(sha):continue
        p=folder/sha
        fetch(url,p,sha)
        yield sha,p

def bank():
    # BeatNet offline frontend, 64 ms Hann, normalized log triangles.
    f=440*2**(np.arange(-100,140)/24)
    ix=np.unique(np.minimum(704,np.rint(f[(f>=30)&(f<=17000)]*1410/22050))).astype(int)
    a,b,c=ix[:-2],ix[1:-1],ix[2:]
    j=np.arange(705)[:,None]
    v=np.maximum(0,np.minimum((j-a)/(b-a),(c-j)/(c-b)))
    assert v.shape==(705,136)
    return (v/v.sum(0)).astype('f')

def features(x):
    blocks=np.lib.stride_tricks.sliding_window_view(np.pad(x,705),1411)[::441]
    filt=bank()
    spec=np.concatenate([np.log10(1+abs(np.fft.rfft(y*np.hanning(1411)))[:,:705]@filt)
                         for y in np.array_split(blocks,1+len(blocks)//800)])
    return np.c_[spec,np.maximum(0,np.diff(spec,axis=0,prepend=spec[:1]))].astype('f')

def main(assets,mixes,refs,probes):
    state.report('Checking CUDA')
    import torch
    if not torch.cuda.is_available():
        print('CUDA unavailable. Choose GPU in Runtime settings.')
        raise SystemExit(42)
    emit(dict(kind='gpu',gpu=torch.cuda.get_device_name(),cuda=torch.version.cuda,torch=str(torch.__version__)))
    state.report('Installing beat engines')
    def install(*args):
        subprocess.run([sys.executable,'-m','pip','install','-q','--disable-pip-version-check',*args],check=True)
    install('beat-this==1.1.0','soxr')
    install('--no-deps','BeatNet==1.1.3')
    state.report('Loading Beat This final0 and BeatNet')
    from beat_this.inference import Audio2Beats
    import BeatNet.model as bn
    import soxr
    torch.manual_seed(42)
    np.random.seed(42)
    torch.set_grad_enabled(False)
    dev='cuda'
    large=Audio2Beats('final0',device=dev)
    net=bn.BDA(272,150,2,dev).eval()
    weight=Path(bn.__file__).parent/'models/model_1_weights.pt'
    net.load_state_dict(torch.load(weight,map_location=dev,weights_only=True))
    def beats(x):
        mono=soxr.resample(x,44100,22050)
        a,d=large(mono,22050)
        net.hidden.zero_()
        net.cell.zero_()
        pred=net.final_pred(net(torch.from_numpy(features(mono)).to(dev)[None])[0])
        assert pred.is_cuda
        u,v=pred[:2].cpu().numpy()
        return dict(large=np.asarray(a).tolist(),down=np.asarray(d).tolist(),
                    independent=(find_peaks(u+v,height=.25,distance=12)[0]/50).tolist(),
                    independent_down=(find_peaks(v,height=.2,distance=38)[0]/50).tolist())
    for label,x in probes():
        if not saved(label):
            emit(dict(kind='probe',label=label,**beats(x)))
    state.report('Installing audio diagnostics')
    install('demucs==4.1.0','torchcrepe==0.0.24','transformers==4.57.6')
    state.report('Loading Demucs and CLAP')
    from demucs.pretrained import get_model
    from demucs.apply import apply_model
    import torchcrepe
    from transformers import ClapAudioModelWithProjection,ClapFeatureExtractor
    dem=get_model('htdemucs_6s').eval().to(dev)
    assert len(dem.sources)==6
    model='laion/larger_clap_music'
    rev='a0b4534a14f58e20944452dff00a22a06ce629d1'
    processor=ClapFeatureExtractor.from_pretrained(model,revision=rev)
    clap=ClapAudioModelWithProjection.from_pretrained(model,revision=rev).eval().to(dev)
    assert all(next(m.parameters()).is_cuda for m in [large.model,net,dem,clap])
    folder=Path('dpr52-input')
    folder.mkdir(exist_ok=True)
    seen={s for _,s in mixes+refs if saved(s)}
    for sha,file in inventory(assets,mixes,refs,folder):
        if sha in seen:
            raise ValueError('duplicate')
        seen.add(sha)
        state.report('Analyzing '+sha[:14])
        torch.manual_seed(int(sha[:8],16))
        np.random.seed(int(sha[:8],16))
        x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(file),'-ar','44100',
            '-ac','2','-f','f32le','-']),'<f4').reshape(-1,2).copy()
        mono=x.mean(1)
        row=beats(mono)
        audio=torch.from_numpy(x.T.copy())
        ref=audio.mean(0)
        stems=apply_model(dem,((audio-ref.mean())/ref.std())[None],device=dev,shifts=0,
                          overlap=.25,split=True)[0].cpu()*ref.std()+ref.mean()
        drums=stems[dem.sources.index('drums')].mean(0).numpy()
        row['drums']=np.asarray(large(drums,44100)[0]).tolist()
        row['stem_rms']=dict(zip(dem.sources,stems.square().mean((1,2)).sqrt().tolist()))
        voice=stems[dem.sources.index('vocals')].mean(0).numpy()
        pitch,conf=torchcrepe.predict(torch.tensor(soxr.resample(voice,44100,16000))[None],16000,
            hop_length=320,batch_size=256,decoder=torchcrepe.decode.weighted_argmax,
            return_periodicity=True,device=dev)
        assert next(torchcrepe.infer.model.parameters()).is_cuda
        hz=pitch[0].cpu().numpy()
        valid=conf[0].cpu().numpy()>.6
        cents=1200*np.log2(np.maximum(hz,1))
        steps=np.diff(cents)[valid[1:]&valid[:-1]]
        row['voiced_fraction']=float(valid.mean())
        row['pitch_step_p90']=float(np.percentile(abs(steps),90)) if len(steps)>100 else None
        row['pitch_windows']=[]
        for i in range(0,len(hz)-99,50):
            if valid[i:i+100].all():
                y=cents[i:i+100]
                slope,intercept=np.polyfit(np.arange(100)/50,y,1)
                p=abs(np.fft.rfft((y-slope*np.arange(100)/50-intercept)*np.hanning(100)))**2
                row['pitch_windows'].append([i/50,round(float(slope),2),round(float(p[8:17].sum()/(p[1:].sum()+1e-8)),3)])
        wav=soxr.resample(mono,44100,48000)
        vec=[]
        for start in range(0,len(wav),480000):
            inputs=processor([wav[start:start+480000]],sampling_rate=48000,return_tensors='pt')
            vec.append(clap(**inputs.to(dev)).audio_embeds)
        emb=torch.nn.functional.normalize(torch.cat(vec),dim=1)
        row['novelty']=(1-(emb[:-1]*emb[1:]).sum(1)).cpu().tolist()
        torch.cuda.synchronize()
        emit(dict(kind='record',sha=sha,seconds=len(x)/44100,**row))
        print('completed',len(seen),'/201',flush=True)
        del stems,audio,ref,voice,drums
    assert len(seen)==201
    emit(dict(kind='done',count=len(seen)))
