"""Verified per-item commits for a single writer."""
import json,hashlib,math,gzip,time,os
from pathlib import Path

def atomic(path,data):
    tmp=path.with_suffix(path.suffix+'.part')
    with tmp.open('wb') as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)

def encode(row):
    return json.dumps(row,allow_nan=False,sort_keys=True,separators=(',',':')).encode()

class State:
    def __init__(self,base,version,ids,labels):
        self.root=base
        self.cache=base/('checks-'+version)
        self.cache.mkdir(exist_ok=True)
        self.ids,self.labels=ids,labels
        self.expected={**dict.fromkeys(ids,'record'),**dict.fromkeys(labels,'probe')}
        self.ok=set()
        for name in self.expected:
            try:
                self.read(name)
                self.ok.add(name)
            except (ValueError,KeyError,TypeError,FileNotFoundError,AttributeError):
                continue

    def valid(self,name,r):
        if r['kind']!=self.expected[name] or r.get('sha',r.get('label'))!=name:
            raise ValueError('wrong identity')
        for field in ('large','down','independent','independent_down'):
            if not isinstance(r[field],list) or not all(math.isfinite(t) and t>=0 for t in r[field]):
                raise ValueError(field)
        if r['kind']=='record':
            if not (r['seconds']>0 and len(r['stem_rms'])==6 and 0<=r['voiced_fraction']<=1
                    and {'drums','pitch_step_p90','pitch_windows','novelty'}<=r.keys()):
                raise ValueError('incomplete recording')

    def read(self,name):
        obj=json.loads((self.cache/(name+'.json')).read_bytes())
        row=obj['row']
        if obj['digest']!=hashlib.sha256(encode(row)).hexdigest():
            raise ValueError('checksum')
        self.valid(name,row)
        return row

    def report(self,stage):
        status=dict(stage=stage,probes=sum(k in self.ok for k in self.labels),
                    recordings=sum(k in self.ok for k in self.ids),total=len(self.expected),updated=time.time())
        atomic(self.root/'counts.json',encode(status))
        print(stage,status['probes'],'probes',status['recordings'],'recordings',flush=True)

    def emit(self,r):
        if r['kind'] in ('gpu','done'):
            atomic(self.cache/(r['kind']+'.json'),encode(r))
            self.report(r['kind'])
            return
        name=r.get('sha',r.get('label'))
        self.valid(name,r)
        atomic(self.cache/(name+'.json'),encode(dict(row=r,digest=hashlib.sha256(encode(r)).hexdigest())))
        self.read(name)
        self.ok.add(name)
        self.report('Checked '+name[:18])

    def finish(self):
        if self.ok!=set(self.expected):
            raise ValueError('incomplete inventory')
        gpu=json.loads((self.cache/'gpu.json').read_bytes())
        done=json.loads((self.cache/'done.json').read_bytes())
        if gpu.get('kind')!='gpu' or done!=dict(kind='done',count=len(self.ids)):
            raise ValueError('invalid run metadata')
        rows=[gpu]+[self.read(k) for k in self.labels+self.ids]+[done]
        data=b''.join(encode(r)+b'\n' for r in rows)
        target=self.root/'DPR52-events.jsonl.gz'
        atomic(target,gzip.compress(data))
        if gzip.decompress(target.read_bytes())!=data:
            raise ValueError('archive verification failed')
        self.report('VERIFIED')
