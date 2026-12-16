"""One full, seeded take per planned job. Preserve anomalous outputs for review."""
import hashlib,json,random,sys,time,traceback,shutil,os
from pathlib import Path
import numpy as np
import soundfile as sf

ACE='ACE-Music/acestep-v15-xl-turbo-diffusers'
AX='200ba991ae448051e14b0183157e35c2d27c9fb0'
HC='4406d1edaddbc0e0adcc94c1206e49c355be6f75'
HEART=[('HeartMuLaGen','1f9ce19c1b55ccbee30eb6f964ed799c299837ba','.'),
       ('HeartMuLa-oss-3B','19b91086458da4b6d863ef0c79eac033f10eb165','HeartMuLa-oss-3B'),
       ('HeartCodec-oss-20260123','58ec14fd02a123316e4fdaa9fe49fa7a902d1a6f','HeartCodec-oss')]

def atomic(p,d):
    tmp=p.with_suffix('.writing')
    tmp.write_text(json.dumps(d,indent=1,allow_nan=False))
    tmp.replace(p)

def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def engine(name):
    import torch
    if name=='ace_xl':
        from diffusers import AceStepPipeline
        dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        pipe=AceStepPipeline.from_pretrained(ACE,revision=AX,torch_dtype=dtype,use_safetensors=True)
        pipe.vae.enable_tiling()
        pipe.enable_model_cpu_offload()
        def draw(b,seed,path):
            params=dict(prompt=b['style'],lyrics=b['lyrics'],bpm=b['bpm'],keyscale=b['key'],timesignature='4',
                        audio_duration=150,vocal_language='en',num_inference_steps=8,guidance_scale=1.,shift=3.)
            out=pipe(**params,generator=torch.Generator(device='cuda').manual_seed(seed))
            sf.write(path,out.audios[0].float().cpu().numpy().T,pipe.sample_rate,subtype='FLOAT')
        return draw,dict(repo=ACE,revision=AX,dtype=str(dtype),steps=8,shift=3,guidance=1.)
    if name!='heartmula_3b':raise ValueError(name)
    from huggingface_hub import snapshot_download
    from heartlib import HeartMuLaGenPipeline
    for repo,rev,sub in HEART:
        snapshot_download('HeartMuLa/'+repo,revision=rev,local_dir='ckpt/'+sub)
    dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    pipe=HeartMuLaGenPipeline.from_pretrained('ckpt',device=torch.device('cuda'),
        dtype={'mula':dtype,'codec':torch.float32},version='3B',lazy_load=True)
    def draw(b,seed,path):
        pipe(dict(lyrics=b['lyrics'],tags=b['style']),max_audio_length_ms=150000,
             save_path=str(path),topk=50,temperature=1.,cfg_scale=3.)
    return draw,dict(weights=HEART,library=HC,dtype=str(dtype),cfg=3.,topk=50,temperature=1.)

def check(file):
    x,sr=sf.read(file,always_2d=True,dtype='float32')
    seconds=len(x)/sr
    flags=[]
    if not 145<=seconds<=155:flags.append('duration')
    if x.shape[1]!=2:flags.append('channels')
    if not np.isfinite(x).all() or not len(x) or np.max(abs(x))<1e-6:flags.append('invalid_audio')
    return dict(sha256=digest(file),duration=seconds,sample_rate=sr,channels=x.shape[1],flags=flags)

def restore(root,j):
    p=root/(j['id']+'.json')
    wav=p.with_suffix('.wav')
    if not p.exists() and not wav.exists():return None
    if not p.exists():raise ValueError('Orphaned WAV retained for review: '+wav.name)
    r=json.loads(p.read_text())
    if r['job']!=j or digest(wav)!=r['sha256']:raise ValueError('Integrity failure: '+p.name)
    return r

def run(root,name,briefs,jobs):
    import torch
    if not torch.cuda.is_available():raise RuntimeError('Select a GPU in Colab')
    root.mkdir(parents=True,exist_ok=True)
    meta=dict(gpu=torch.cuda.get_device_name(),cuda=torch.version.cuda,torch=str(torch.__version__),model=name)
    atomic(root/'device.json',meta)
    assert len(jobs)==54 and all(j['model']==name for j in jobs)
    prompts={b['id']:b for b in briefs}
    saved=[r for j in jobs if (r:=restore(root,j))]
    known={r['sha256'] for r in saved}
    if len(saved)==54:
        print('All 54 slots already recorded')
        return
    draw,settings=engine(name)
    print('Loaded',name,meta,'Resuming at',len(saved),flush=True)
    for j in jobs:
        if any(r['job']==j for r in saved):continue
        b=prompts[j['brief']]
        if hashlib.sha256(json.dumps(b,sort_keys=True).encode()).hexdigest()!=j['prompt_sha256']:raise ValueError('brief')
        seed=j['seed']
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        torch.cuda.reset_peak_memory_stats()
        start=time.time()
        local=Path(j['id']+'.wav')
        tmp=root/(j['id']+'.partial')
        with torch.no_grad():draw(b,seed,local)
        torch.cuda.synchronize()
        peak=torch.cuda.max_memory_allocated()
        if peak<=0:raise RuntimeError('No CUDA allocation')
        audit=check(local)
        if audit['sha256'] in known:audit['flags'].append('duplicate')
        record=dict(job=j,settings=settings,device=meta,wall_seconds=time.time()-start,peak_cuda_bytes=peak,**audit)
        shutil.copyfile(local,tmp)
        if digest(tmp)!=audit['sha256']:raise IOError('Drive checksum failed')
        tmp.replace(tmp.with_suffix('.wav'))
        atomic(tmp.with_suffix('.json'),record)
        known.add(record['sha256'])
        saved.append(record)
        local.unlink()
        atomic(root/'progress.json',dict(recorded=len(saved),planned=54,flagged=sum(bool(r['flags']) for r in saved)))
        print(len(saved),'/54',j['id'],round(record['duration'],2),record['flags'],flush=True)
        if 'invalid_audio' in record['flags'] or 'duplicate' in record['flags']:
            raise RuntimeError('Review anomalous output before continuing')
    print('COMPLETE • 54 recorded slots. Check flags before inclusion.',flush=True)
