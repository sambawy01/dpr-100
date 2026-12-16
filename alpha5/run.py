import json, subprocess, sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from alpha2.separate import verify
from .detect import measure, SR


def task(args):
    root,d=args
    path=root/'release/mixes'/d['file']
    verify(path,d['sha256'])
    audio=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),
                                  '-ar',str(SR),'-ac','2','-f','f32le','-'])
    a=np.frombuffer(audio,'<f4').reshape(-1,2)
    data=dict(sha=d['sha256'],duration=len(a)/SR,**measure(a))
    (root/'direct5final'/(d['sha256']+'.json')).write_text(json.dumps(data,allow_nan=False))
    return d['sha256']


if __name__=='__main__':
    root=Path(sys.argv[1])
    (root/'direct5final').mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        for i,s in enumerate(pool.map(task,[(root,d) for d in json.loads(Path('pilot/v23-162.json').read_text())])):
            print(i+1,s,flush=True)
