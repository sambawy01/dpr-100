"""Sustained-partial tests. Neither key nor chord identity contributes to Core."""
import numpy as np
from scipy.ndimage import maximum_filter1d
from .separate import DT,SR,N


def control_key(accomp):
    # Duration-pooled profile match, independent of target. Diagnostic only.
    mag=accomp[:,:152]
    r,f=np.where((mag[:,1:-1]>mag[:,:-2])&(mag[:,1:-1]>mag[:,2:])
                 &(mag[:,1:-1]>.1*mag.max(axis=1,keepdims=True)))
    f+=1
    ok=f>=5
    hz=SR/N*f[ok]
    pitch=np.rint(69+12*np.log2(hz/440)).astype(int)%12
    hist=np.bincount(pitch,weights=mag[r[ok],f[ok]]**.6,minlength=12)
    profiles=np.array([np.roll(p,n) for n in range(12) for p in [
        [6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88],
        [6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17]]])
    corr=np.corrcoef(np.vstack([hist,profiles]))[0,1:]
    return int(corr.argmax()),float(np.ptp(np.sort(corr)[-2:]))


def instability(mag):
    # Local, sub-bin curvature of persistent accompaniment partials, in cents.
    # A fixed pitch offset, key change or steady bend isn't scored against A440.
    m=mag[:,:240]
    idx=np.arange(m.shape[1])
    keep=(m==maximum_filter1d(m,3,axis=1))&(m>.17*m.max(axis=1,keepdims=True))
    keep&=(idx>=30)&(idx<=232)
    r,k=np.where(keep[2:-2])
    r+=2
    def locate(d):
        pos=k+np.argmax(m[(r+d)[:,None],k[:,None]+np.arange(-2,3)],axis=1)-2
        l,c,h=[np.log(1e-7+m[r+d,pos+j]) for j in [-1,0,1]]
        frac=np.clip(.5*(l-h)/np.minimum(l-2*c+h,-1e-6),-.5,.5)
        return 1200*np.log2(pos+frac),c,keep[r+d,pos]
    a,la,left=locate(-2)
    b,lb,_=locate(0)
    c,lc,right=locate(2)
    active=np.max(m,axis=1)>.04*np.percentile(m.max(axis=1),90)
    good=left&right&(abs(c-a)<32)&(abs(b-a)<65)&(abs(b-c)<65)
    good&=active[r]&(abs(lb-la)<.7)&(abs(lb-lc)<.7)
    # Ignore mask edges and endpoint truncation.
    good&=(r%512>=4)&(r%512<508)
    e=abs(b-(a+c)/2)[good]
    if len(e)<50:
        raise ValueError('insufficient persistent pitched evidence')
    return dict(observations=len(e),median_cents=float(np.median(e)),
                tail_cents=float(np.percentile(e,90)),jumps_pct=float(100*np.mean(e>15)))


def interruptions(source,mix):
    # Approximately 93 ms between flanks. Restrict to a continuing spectral shape.
    # Require the same energy dip in the original bins to reject mask-only changes.
    def pools(x):
        return np.sqrt(np.sum(x[:,10:490].reshape(-1,60,8)**2,axis=2))
    a=pools(source)
    full=pools(mix)
    power=np.linalg.norm(a,axis=1)
    u=a/np.maximum(power[:,None],1e-7)
    same=np.sum(u[:-4]*u[4:],axis=1)
    support=np.minimum(a[:-4],a[4:])
    support/=np.maximum(np.linalg.norm(support,axis=1,keepdims=True),1e-7)
    stable=(same>.92)&(np.minimum(power[:-4],power[4:])>.10*np.percentile(power,95))
    stable&=(abs(np.log((power[:-4]+1e-7)/(power[4:]+1e-7)))<.45)
    r=np.arange(2,len(a)-2)
    stable&=(r%512>=4)&(r%512<508)
    def loss(z):
        energy=[np.sum(support*b,axis=1) for b in (z[:-4],z[2:-2],z[4:])]
        return 20*np.log10((np.minimum(energy[0],energy[2])+1e-6)/(energy[1]+1e-6))
    evidence=np.minimum(loss(a),loss(full))
    values=evidence[stable]
    if len(values)<20:
        raise ValueError('insufficient sustained source evidence')
    return dict(frames=len(values),tail_db=float(max(0,np.percentile(values,98))),
                gap_pct=float(100*np.mean(values>6)),
                candidates_s=np.round(r[stable&(evidence>9)]*DT,3).tolist())


def translation(stereo,mono):
    # Compare each 0.5s window with its own stereo reference. No EQ or width target.
    n=len(stereo)//22*22
    s=stereo[:n].reshape(-1,22,stereo.shape[1]).mean(axis=1)
    m=mono[:n].reshape(s.shape[0],22,-1).mean(axis=1)
    active=s.sum(axis=1)>s.sum(axis=1).max()*1e-4
    s,m=s[active],m[active]
    occupied=s>s.sum(axis=1,keepdims=True)*.001
    loss=10*np.log10((s+1e-9)/(m+1e-9))
    w=np.sqrt(s)*occupied
    w/=np.maximum(w.sum(axis=1,keepdims=True),1e-8)
    # A global level trim is free. Remaining band variation needs EQ or phase work.
    tilt=np.sqrt(np.sum(w*(loss-np.sum(w*loss,axis=1,keepdims=True))**2,axis=1))
    cancel=np.sum(w*np.maximum(0,loss-3.0103),axis=1)
    return dict(tilt_db=float(np.median(tilt)),tilt_tail=float(np.percentile(tilt,90)),
                cancellation_db=float(np.percentile(cancel,95)),
                severe_pct=float(100*np.mean(np.any((loss>9)&occupied,axis=1))))
