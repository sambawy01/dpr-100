"""Direct stereo analysis, no separator or mask files."""
import sys, json, subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.fft import rfft
from scipy.signal.windows import hann
from alpha2.separate import verify, N, HOP, SR
from alpha2.sources import instability, interruptions
from alpha2.clock import analyze, pulse
from .music import measure


def spectrum(a):
    frames=np.lib.stride_tricks.sliding_window_view(
        np.pad(a,((N//2,N//2),(0,0))),N,axis=0)[::HOP]
    window=hann(N,sym=False).astype('f')
    return np.concatenate([abs(rfft(frames[i:i+512]*window))[:,:,:560].mean(axis=1)
                           for i in range(0,len(frames),512)])


def direct(mag,old,seconds):
    clock=analyze(old['beat_times'],old['downbeat_times'],pulse(mag),seconds)
    # Two identical half weights in the frozen scorer give one ten-point mix test.
    gap=interruptions(mag,mag)
    return dict(clock=clock,harmony=instability(mag),voice=gap,band=gap)


def run(args):
    root,d,old=args
    sha=d['sha256']
    path=root/'release/mixes'/d['file']
    verify(path,sha)
    a=np.frombuffer(subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),
                  '-ar',str(SR),'-ac','2','-f','f32le','-']),'<f4').reshape(-1,2)
    if abs(len(a)/SR-old['duration'])>.05 or old['sha256']!=sha:
        raise ValueError(sha)
    mag=spectrum(a)
    r=direct(mag,old,len(a)/SR)
    notes=measure(sha,old,r,mag)
    (root/'direct4'/(sha+'.json')).write_text(json.dumps(dict(sha=sha,raw=r,notes=notes),allow_nan=False))
    return sha


if __name__=='__main__':
    root=Path(sys.argv[1])
    (root/'direct4').mkdir(exist_ok=True)
    old=json.loads(Path('alpha/results/measurements.json').read_text())
    panel=json.loads(Path('pilot/v23-162.json').read_text())
    with ProcessPoolExecutor(2) as pool:
        for i,s in enumerate(pool.map(run,[(root,d,old[d['id']]) for d in panel])):
            print(i+1,s,flush=True)
