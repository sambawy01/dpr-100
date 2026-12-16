from pathlib import Path
import json,sys
import numpy as np
from scipy.signal import find_peaks
from alpha4.audit import read
from alpha.report import write_csv
from beta3.ensemble import f1
from .features import labfile
from .grid import resolve

def run(root,folder,out):
    events=json.loads(Path('beta3/results/lab_events.json').read_text())
    rows=[]
    for r in read(Path('beta3/results/lab.csv')):
        s=r['sha']
        v=events[s]
        low,p=np.load(folder/(s+'.npy'))
        with np.load(labfile(root,r).parent/(s+'.npz')) as z:
            down=find_peaks(z['logits'][1],height=0,distance=38)[0]/50
        t,d,b=resolve(v["consensus"],low,p,down)
        truth=v['truth']
        db=truth[::int(r['meter'])]
        anchors=b.pop('anchors')
        legacy=r['group']=='legacy'
        rows.append(dict(sha=s,group=r['group'],case=r['case'],texture=r['texture'],actual=r['meter'],
            **d,**b,b3=f1(v['consensus'],truth,.07),b4=f1(t,truth,.07),
            neural_db=None if legacy else f1(down,db,.07),
            db_f1=None if legacy else f1(anchors,db,.07)))
    write_csv(out/'lab.csv',rows)
    for group in sorted(set(r['group'] for r in rows)):
        a=[r for r in rows if r['group']==group]
        print(group,len(a),sum(r['phase']=='shifted' for r in a),sum(bool(r['meter']) for r in a))
        for k in ['b3','b4','neural_db','db_f1']:
            if a[0][k]!=None:
                print(k,np.mean([r[k] for r in a]))
if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
