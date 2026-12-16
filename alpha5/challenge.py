"""Fixed timestamps and four widths. Leave carrier, timing and detector untouched."""
import json
import subprocess
import sys
from pathlib import Path
import numpy as np
from alpha.report import write_csv
from alpha2.separate import verify
from .detect import gaps, SR


def challenge(root):
    for row in json.loads(Path('pilot/v23-162.json').read_text()):
        p=root/'release/mixes'/row['file']
        verify(p,row['sha256'])
        buf=subprocess.check_output(['ffmpeg','-v','error','-ss','30','-i',str(p),'-t','8',
                                     '-ar',str(SR),'-ac','2','-f','f32le','-'])
        x=np.frombuffer(buf,'<f4').reshape(-1,2)
        if len(x)!=8*SR:
            raise ValueError(p)
        def events(a):
            r=gaps(a)
            return r['hard_ms']+r['band_ms']
        original=events(x)
        cases=list(enumerate([5,10,20,50],1))
        a=x.copy()
        for i,n in cases:
            start=(2*i-1)*SR
            a[start:start+12*n]=0
        edited=events(a)
        for i,n in cases:
            def matched(times):
                return int(any(abs(t-(2*i-1)*1000)<=12 for t in times))
            yield dict(track=row['id'],ms=n,original=matched(original),injected=matched(edited))


if __name__=='__main__':
    write_csv(Path(sys.argv[2])/'challenge.csv',list(challenge(Path(sys.argv[1]))))
