"""Check each blind WAV for duration, unlabelled PCM and alias coverage."""
import json, sys, struct
from pathlib import Path
from alpha4.audit import read
from .validate import audit


def check(folder):
    inv={d['id']:d for d in json.loads(Path('pilot/v23-162.json').read_text())}
    key=read(folder/'PRIVATE.csv')
    audit(key,set(inv))
    for row in key:
        path=folder/row['panel']/(row['code']+'.wav')
        with path.open('rb') as f:
            header=f.read(12)
            if header[:4]!=b'RIFF' or header[8:]!=b'WAVE':
                raise ValueError('wrong container')
            if int.from_bytes(header[4:8],'little')+8!=path.stat().st_size:
                raise ValueError('file size')
            seen=set()
            while chunk:=f.read(8):
                kind,n=struct.unpack('<4sI',chunk)
                if kind in seen or kind not in (b'fmt ',b'fact',b'data'):
                    raise ValueError('metadata or duplicate chunk')
                seen.add(kind)
                if kind==b'fmt ':
                    if struct.unpack('<HHIIHH',f.read(n)[:16])!=(3,2,44100,352800,8,32):
                        raise ValueError('unexpected audio format')
                else:
                    if kind==b'data' and abs(n/352800-inv[row['track']]['duration_sec'])>.2:
                        raise ValueError('duration')
                    f.seek(n,1)
            if not {b'data',b'fmt '}<=seen or f.tell()!=path.stat().st_size:
                raise ValueError('incomplete file')
    return dict(checked=len(key),tracks=len(inv),panels=len({r['panel'] for r in key}))


if __name__=='__main__':
    print(json.dumps(check(Path(sys.argv[1]))))
