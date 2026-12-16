"""Follow-up stress test on actual backgrounds with matched synthetic leads."""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from alpha.report import write_csv
from alpha2.separate import verify
from .detect import measure, SR


def run(root):
    t=np.arange(SR*8)/SR
    for row in json.loads(Path('pilot/v23-162.json').read_text()):
        path=root/'release/mixes'/row['file']
        sha=row['sha256']
        verify(path,sha)
        audio=subprocess.check_output(['ffmpeg','-v','error','-ss','45','-i',str(path),'-t','8',
                                     '-ar',str(SR),'-ac','2','-f','f32le','-'])
        a=np.frombuffer(audio,'<f4').reshape(-1,2)
        rng=np.random.default_rng(int(sha[:8],16))
        f=rng.uniform(390,800)
        rate=rng.uniform(4,7)
        depth=rng.uniform(20,50)
        amp=np.sqrt(np.mean(a*a))
        rowout=dict(track=row['id'],hz=f,rate=rate,cents=depth)
        for kind,excursion in [('straight',np.zeros(len(t))),('vibrato',depth*np.sin(2*np.pi*rate*t))]:
            phase=np.cumsum(f*2**(excursion/1200))*2*np.pi/SR
            data=measure(a+.8*amp*np.sin(phase).astype('f')[:,None])
            rowout[kind]=data['harmony']+data['performance']
            rowout[kind+'_harmony']=data['harmony']
        rowout['change']=rowout['vibrato']-rowout['straight']
        yield rowout


if __name__=='__main__':
    write_csv(Path(sys.argv[2])/'overlay.csv',list(run(Path(sys.argv[1]))))
