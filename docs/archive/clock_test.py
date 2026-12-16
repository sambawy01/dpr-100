import numpy as np
import dpr100 as d
sr=44100
t=np.arange(round(.08*sr))/sr
kick=np.sin(2*np.pi*(90*t-160*t*t))*np.exp(-50*t)
for delay in (0,0.120,0.250):
    x=np.zeros(150*sr,dtype=np.float32)
    for b in range(300):
        if 160<=b<192:continue
        start=round((b*.5+(.0 if b<192 else delay))*sr)
        x[start:start+len(kick)]=kick
    vals=d.evaluate_pillar1_temporal(x,x,sr,120.)
    print('delay',delay,vals[:-1],len(vals[-1]),vals[-1][:4],vals[-1][-4:],flush=True)
