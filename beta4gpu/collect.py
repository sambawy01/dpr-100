"""Only save tagged experiment output. CLI handles all authorization on the terminal."""
import base64,json,sys,zlib
from pathlib import Path

def collect(lines,out):
    count=0
    with out.open('x') as f:
        for line in lines:
            if 'DPR4DATA ' not in line:
                print(line,end='',flush=True)
                continue
            payload=line.split('DPR4DATA ',1)[1].strip()
            obj=json.loads(zlib.decompress(base64.b64decode(payload,validate=True)))
            if obj['kind'] not in ('record','gpu','done','probe'):
                raise ValueError('event type')
            f.write(json.dumps(obj,allow_nan=False)+'\n')
            f.flush()
            count+=obj['kind']=='record'
        if count!=201:
            raise ValueError('incomplete GPU output')

if __name__=='__main__':
    collect(sys.stdin,Path(sys.argv[1]))
