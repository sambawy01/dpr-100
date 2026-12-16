"""Full native-file verification and 12 kHz stereo replay."""
import json
import sys
import subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from alpha2.separate import verify
from alpha5.detect import gaps, SR
from .pitch import pitch


def task(args):
    root,d=args
    path=root/'release/mixes'/d['file']
    sha=d['sha256']
    verify(path,sha)
    buf=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),
                                 '-ar',str(SR),'-ac','2','-f','f32le','-'])
    a=np.frombuffer(buf,'<f4').reshape(-1,2)
    if not np.isfinite(a).all():
        raise ValueError(sha)
    out=root/'replay7'
    np.save(out/(sha+'.npy'),a)
    data=dict(sha=sha,seconds=len(a)/SR,**pitch(a),band_ms=gaps(a)['band_ms'])
    (out/(sha+'.json')).write_text(json.dumps(data,allow_nan=False))
    return sha


if __name__=='__main__':
    root=Path(sys.argv[1])
    (root/'replay7').mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as pool:
        for i,s in enumerate(pool.map(task,[(root,d) for d in json.loads(Path('pilot/v23-162.json').read_text())])):
            print(i+1,s,flush=True)
