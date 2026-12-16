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
    peaks=vals[-1]
    beat=np.r_[np.arange(160),np.arange(192,300)]
    assert len(beat)==len(peaks)
    offset=np.median(peaks[:16]-.5*beat[:16])
    residual=(peaks-.5*beat-offset)*1000
    return_error=np.median(residual[160:164])-np.median(residual[156:160])
    print(delay,vals[0],np.round(np.array([return_error,np.quantile(abs(residual),.95),np.mean(abs(residual)<=30)]),3),flush=True)
