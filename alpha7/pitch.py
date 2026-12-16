"""Alpha 5 trajectory regression with gain-relative persistence."""
import numpy as np
from scipy.ndimage import maximum_filter1d
from alpha5.detect import stft


def pitch(a):
    # Trace a dominant local maximum in both directions across 130 ms.
    m=stft(a,768,120,2048)[:,:440]
    peak=(maximum_filter1d(m,3,axis=1)==m)&(m>.18*m.max(axis=1,keepdims=True))
    level=m.max(axis=1)
    t,k=np.where(peak[6:-6:3,52:410])
    t=t*3+6
    k=k+52
    keep=level[t]>.05*np.percentile(level,90)
    freq=np.zeros((len(t),13))
    # Qualify relative peak support independently of common gain modulation.
    # Keep a per-frame floor so a near-silent valley cannot provide a pitch.
    floor=.025*np.percentile(level,90)
    scale=np.maximum(level,1e-10)
    amp=m[t,k]/scale[t]
    for direction in (-1,1):
        pos=k
        for j in range(7):
            ix=t+j*direction
            pos=np.clip(pos+np.argmax(m[ix[:,None],pos[:,None]+np.arange(-2,3)],axis=1)-2,2,437)
            l,c,h=[np.log(m[ix,pos+d]+1e-8) for d in (-1,0,1)]
            loc=pos+np.clip(.5*(l-h)/np.minimum(l-2*c+h,-1e-7),-.5,.5)
            freq[:,6+direction*j]=1200*np.log2(loc)
            relative=m[ix,pos]/scale[ix]
            keep&=peak[ix,pos]&(relative>.5*amp)&(relative<2*amp)&(level[ix]>floor)
    y=freq[keep]
    if len(y)<30:
        raise ValueError('insufficient pitch evidence')
    y-=y.mean(axis=1,keepdims=True)
    x=np.arange(-6,7)*.01
    # Project out a glide and one smooth periodic excursion at a time.
    def residual(rate):
        w=2*np.pi*rate*x
        basis=np.column_stack([np.ones(13),x,np.cos(w),np.sin(w)])
        return np.sqrt(np.mean((y-y@(basis@np.linalg.pinv(basis)))**2,axis=1))
    err=np.minimum.reduce([residual(rate) for rate in (3,5,7,9)])
    med,p90=np.percentile(err,[50,90])
    tail=100*np.mean(err>12)
    value=5/(1+(med/5)**2)+7/(1+(p90/14)**2)+3/(1+(tail/10)**2)
    return dict(harmony=float(value),windows=len(err),median=float(med),p90=float(p90),
                over12=float(tail))
