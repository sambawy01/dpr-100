"""Stereo partial trajectories and short, bounded holes. No model inputs."""
import numpy as np
from scipy.fft import rfft
from scipy.signal.windows import hann
from scipy.ndimage import maximum_filter1d
from scipy.signal import find_peaks

SR=12000


def stft(a,n,hop,size):
    frames=np.lib.stride_tricks.sliding_window_view(a,n,axis=0)[::hop]
    window=hann(n,sym=False).astype('f')
    return np.concatenate([abs(rfft(frames[i:i+1024]*window,n=size)).mean(axis=1)
                           for i in range(0,len(frames),1024)])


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
    amp=m[t,k]
    for direction in (-1,1):
        pos=k
        for j in range(7):
            ix=t+j*direction
            pos=np.clip(pos+np.argmax(m[ix[:,None],pos[:,None]+np.arange(-2,3)],axis=1)-2,2,437)
            l,c,h=[np.log(m[ix,pos+d]+1e-8) for d in (-1,0,1)]
            loc=pos+np.clip(.5*(l-h)/np.minimum(l-2*c+h,-1e-7),-.5,.5)
            freq[:,6+direction*j]=1200*np.log2(loc)
            keep&=peak[ix,pos]&(m[ix,pos]>.5*amp)&(m[ix,pos]<2*amp)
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


def gaps(a):
    # Short-time magnitude valleys in persistent narrow bands.
    m=stft(a,192,24,256)[:,3:88]
    top=m.max(axis=1)
    floor=.04*np.percentile(top,95)
    # Search candidate start flanks, requiring stable energy before the gap.
    p=maximum_filter1d(m,3,axis=1)==m
    t,k=np.where(p[10:-54]&(m[10:-54]>.26*top[10:-54,None])&(m[10:-54]>floor))
    t+=10
    amp=m[t,k]
    keep=(m[t+6,k]<amp*.3)&(abs(m[t-6,k]-amp)<.18*amp)
    t,k,amp=t[keep],k[keep],amp[keep]
    # Independent point samples can match by chance in a dense arrangement.
    # Require a sustained local maximum and comparable levels across both wings.
    stable=np.ones(len(t),dtype=bool)
    for j in range(2,11,2):
        stable&=p[t-j,k]&(abs(m[t-j,k]-amp)<.12*amp)
    t,k,amp=t[stable],k[stable],amp[stable]
    best=np.zeros(len(m))
    for width in range(11,44):
        b=m[t+width,k]
        ok=(abs(b-amp)<.2*amp)&(abs(m[t+width+6,k]-amp)<.2*amp)&p[t+width,k]
        ok&=(m[t+width-6,k]<.3*amp)&(m[t+width//2,k]<.25*amp)
        for j in range(2,11,2):
            ok&=p[t+width+j,k]&(abs(m[t+width+j,k]-amp)<.12*amp)
        np.maximum.at(best,t[ok],amp[ok])
    events=(find_peaks(best,distance=50)[0]*2+14).tolist()
    # Parallel 1 ms total power path for very short broadband cuts.
    env=np.sqrt(np.mean(a[:len(a)//12*12].reshape(-1,24)**2,axis=1))
    base=np.percentile(env,95)
    if base<1e-6:
        raise ValueError('silent')
    low=env<base*.003
    edges=np.diff(np.r_[0,low.astype(int),0])
    hard=[]
    for i,j in zip(np.where(edges==1)[0],np.where(edges==-1)[0]):
        if 5<=j-i<=90 and i>=10 and j<len(env)-10:
            if min(env[i-10:i].mean(),env[j:j+10].mean())>.1*base:
                hard.append(int(i))
    events=[int(i) for i in events if all(abs(i-j)>60 for j in hard)]
    rate=(len(hard)+.5*len(events))*60*SR/len(a)
    return dict(hard_ms=hard,band_ms=events,rate=rate,performance=10/(1+(rate/6)**2))


def measure(a):
    if a.ndim!=2 or a.shape[1]!=2 or len(a)<2*SR or not np.isfinite(a).all():
        raise ValueError('invalid stereo audio')
    return {**pitch(a),**gaps(a)}
