"""Alpha 3 transcription with an unmasked mix at matching bandwidth."""
from alpha3.recognize import decode, model, logmel, verify
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from scipy import signal
import sys, json

def recognize(args):
    import ctranslate2 as ct
    path,sha,folder,out=args
    verify(path,sha)
    engine,tok=model(folder)
    x=signal.resample_poly(decode(path,11025),640,441)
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
    mixes,folder,out=map(Path,sys.argv[1:4])
    out.mkdir(exist_ok=True,parents=True)
    data=json.loads(Path('pilot/v23-162.json').read_text())
    with ProcessPoolExecutor(int(sys.argv[4])) as pool:
        jobs=[pool.submit(recognize,(mixes/d['file'],d['sha256'],folder,out))
              for d in data if not (out/(d['sha256']+'.json')).exists()]
        for i,f in enumerate(as_completed(jobs)):
            print(i+1,f.result(),flush=True)
