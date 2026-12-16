"""Measure untouched reference releases with Alpha 7 components."""
import json, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
from alpha.features import read, physical, transformations
from alpha.rhythm import timing
from alpha.beats import process, verify
from alpha.report import write_csv
from alpha2.extract import faults, cuts
from alpha2.clock import analyze, pulse
from alpha2.sources import translation
from alpha4.lab import spectrum, bands, SR
from alpha5.detect import gaps
from alpha6.core import core
from alpha7.pitch import pitch
from alpha7.continuity import continuity
from alpha7.lab import unaffected


def measure(job):
    root,d=job
    sha=d['sha256']
    source=root/'refs'/d['url'].split('/')[-1]
    if not source.exists():
        subprocess.run(['curl','-fsSL','--retry','3',d['url'],'-o',source],check=True)
    verify(source,sha)
    cache=root/'refbeats'
    process((source,sha,None,root/'models',cache))
    with np.load(cache/(sha+'.npz')) as z:
        beat=timing(z['logits'],z['mel'].astype('f'))
    sr=d['sr']
    native=read(source)
    r=physical(native,sr)
    def decode(rate):
        cmd=['ffmpeg','-nostdin','-v','error','-i',str(source),'-ar',str(rate),'-ac','2','-f','f32le','-']
        return np.frombuffer(subprocess.check_output(cmd),'<f4').reshape(-1,2)
    x=decode(SR)
    secs=len(x)/SR
    stereo,mono=bands(x)
    clock=analyze(beat['beat_times'],beat['downbeat_times'],pulse(spectrum(x)),secs)
    raw=dict(duration=secs,clock=clock,signal=faults(native,sr),translation=translation(stereo,mono),
             peak=r['true_peak'],dc=r['dc_db'],cuts=cuts(native,sr,beat['downbeat_times']),
             transforms=transformations(resample_poly(native.mean(axis=1),12000,sr)))
    a=decode(12000)
    parts=unaffected(raw)
    parts.update(harmony=pitch(a)['harmony'],performance=continuity(a,gaps(a)['band_ms'])['performance'])
    return dict(artist=d['artist'],title=d['title'],sha256=sha,seconds=secs,core=core(parts),**parts)


if __name__=='__main__':
    root=Path(sys.argv[1])
    for name in ('refs','refbeats'):
        (root/name).mkdir(exist_ok=True)
    refs=json.loads(Path('beta1/catalog.json').read_text())
    rows=[]
    with ProcessPoolExecutor(2) as pool:
        for row in pool.map(measure,[(root,d) for d in refs]):
            rows.append(row)
            print(len(rows),row['title'],flush=True)
    write_csv(Path(sys.argv[2]),rows)
