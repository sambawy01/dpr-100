"""Test the competing half-beat phase without claiming to identify musical intent."""
import json,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from scipy.signal import butter,sosfilt
import numpy as np
from alpha4.audit import read
from alpha.report import write_csv
from beta2.replay import jobs,verify
from .engines import decode,SR
from .ensemble import f1


def rises(x):
    y=sosfilt(butter(3,[35,140],fs=SR,btype='bandpass',output='sos'),x)
    power=np.mean(y[:len(y)//441*441].reshape(-1,441)**2,axis=1)
    c=np.r_[0,np.cumsum(power)]
    # MIDI-like kicks have steep low-frequency attacks. A competing bass
    # accent cannot, by itself, establish the intended beat phase.
    floor=np.percentile(power,95)*.01+1e-12
    db=10*np.log10((c[6:]-c[:-6])/6+floor)
    return np.pad(db[6:]-db[:-6],(6,5))


def phase(t,db):
    t=np.asarray(t)
    if len(t)<2:
        return dict(on=0.,between=0.,flag='unknown'),[]
    dt=np.diff(t)
    ok=abs(dt/np.median(dt)-1)<.25
    mid=((t[1:]+t[:-1])/2)[ok]
    def support(events):
        if not len(events):
            return 0.
        idx=np.rint(events*100).astype(int)
        hit=np.max(db[np.clip(idx[:,None]+np.arange(-2,3),0,len(db)-1)],axis=1)
        return float(np.mean(hit>=6))
    on=support(t[:-1][ok])
    between=support(mid)
    flag='unknown'
    if len(mid)>=16:
        if between>=.6 and between-on>=.25:
            flag='competing'
        elif on>=.6 and on-between>=.25:
            flag='supported'
    return dict(on=on,between=between,flag=flag),mid.tolist()


def task(args):
    path,sha,out=args
    verify(path,sha)
    db=rises(decode(path))
    np.save(out/(sha+'.npy'),db)
    return sha


def lab(root,out):
    lab=read(out/'lab.csv')
    events=json.loads((out/'lab_events.json').read_text())
    rows=[]
    for r in lab:
        folder='b2lab' if r['group']=='legacy' else 'b3lab'
        name=(r['case']+'-'+r['texture'] if folder=='b2lab' else '-'.join(
            r[k] for k in ['bpm','meter','texture','case']))
        path=root/folder/(name+'.wav')
        verify(path,r['sha'])
        v=events[r['sha']]
        result,alt=phase(v['consensus'],rises(decode(path)))
        rows.append(dict(sha=r['sha'],group=r['group'],case=r['case'],**result,
            raw=r['consensus_f1'],alternative=f1(alt,v['truth'],.07)))
    write_csv(out/'phase.csv',rows)


if __name__=='__main__':
    root,folder,out=map(Path,sys.argv[1:])
    folder.mkdir(exist_ok=True)
    with ProcessPoolExecutor(2) as pool:
        for i,s in enumerate(pool.map(task,[(p,sha,folder) for p,sha,*_ in jobs(root)])):
            print(i+1,s,flush=True)
    lab(root,out)
