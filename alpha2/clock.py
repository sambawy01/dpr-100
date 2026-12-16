"""A fixed-clock profile for the 4/4 briefs. No prompt or model inputs."""
import numpy as np
from scipy.signal import find_peaks
from .separate import DT


def wrap(v):
    return (v+.5)%1-.5


def peaks(signal, dt, low, high, count=12):
    # A fine frequency grid without a large time-by-frequency matrix.
    size=2**int(np.ceil(np.log2(max(8*len(signal),2400/dt))))
    spectrum=np.abs(np.fft.rfft(signal-signal.mean(),size))
    band=np.arange(int(np.ceil(low*dt*size)),int(high*dt*size)+1)
    ix=find_peaks(spectrum[band],distance=max(1,size//len(signal)))[0]
    if len(ix)==0:
        ix=[int(np.argmax(spectrum[band]))]
    ids=band[ix]
    ids=ids[np.argsort(-spectrum[ids])[:count]]
    return ids/(dt*size),spectrum[ids]


def pulse(backing):
    # Positive flux per band, separately whitened, independent of neural beats.
    amp=np.sqrt(backing[:,:550].reshape(len(backing),55,10).sum(axis=2))
    rise=np.maximum(0,np.diff(amp,axis=0,prepend=amp[:1]))
    return np.mean(rise/(np.percentile(rise,95,axis=0)+.001),axis=1)


def phase_steps(times, period, residual, radius):
    # Confirm displaced plateaus across stable bars. Gaps themselves are free.
    if len(times)<radius*2:
        return []
    chunks=np.lib.stride_tricks.sliding_window_view(residual, radius)
    center=chunks[:,0]
    diff=wrap((chunks-center[:,None])/period)*period
    med=center+np.median(diff,axis=1)
    spread=np.median(abs(diff-np.median(diff,axis=1)[:,None]),axis=1)
    # A long gap magnifies tiny errors in the global rate. Estimate the
    # local slope on the two flanks only. Extrapolate only if both agree.
    tc=np.lib.stride_tricks.sliding_window_view(times, radius)
    span=4 if radius>=8 else 1
    dt=tc[:,span:]-tc[:,:-span]
    slope=np.median(wrap(dt/period)*period/dt,axis=1)
    before,after=slope[:-radius],slope[radius:]
    width=np.median(tc[radius:],axis=1)-np.median(tc[:-radius],axis=1)
    correct=(width>1.4*radius*period)&(abs(before-after)<.006)&(abs(before+after)<.02)
    drift=np.where(correct,width*.5*(before+after),0)
    size=abs(wrap((med[radius:]-med[:-radius]-drift)/period))*period
    stable=(spread[:-radius]<.023)&(spread[radius:]<.023)
    # Only allow the actual split at a gap, not nearby overlapping windows.
    gaps=np.flatnonzero(np.diff(times)>1.75*period)+1
    for g in gaps:
        distance=abs(np.arange(len(size))+radius-g)
        stable[(distance>0)&(distance<radius)]=False
    events=[]
    for i in np.argsort(-size):
        if size[i]<.035:
            break
        t=times[i+radius]
        if stable[i] and all(abs(t-u)>radius*.5*period for u,_ in events):
            events.append([round(float(t),3),round(float(size[i]*1000),2)])
    return events


def warp(t,period,err):
    # Calibration anchors on alternating beats. Do not fit through a missing pulse.
    k=np.rint((t-t[0]-(err-err[0])/1000)/period).astype(int)
    if np.any(np.diff(k)<=0):
        k=np.r_[0,np.cumsum(np.maximum(1,np.rint(np.diff(t)/period)))]
    offset=1000*(t-k*period)
    train=np.arange(0,len(k),2)
    test=np.arange(1,train[-1],2)
    markers=[0,int(train[-1])]
    while len(markers)<len(train):
        d=abs(offset-np.interp(k,k[markers],offset[markers]))
        if d[train].max()<=35:
            break
        markers.append(int(train[np.argmax(d[train])]))
        markers.sort()
    d=abs(offset-np.interp(k,k[markers],offset[markers]))
    return (len(markers)-2)*60/(t[-1]-t[0]),float(np.percentile(d[test],90))


def analyze(times,downbeats,flux,seconds):
    t=np.asarray(times)
    down=np.asarray(downbeats)
    if len(t)<24 or np.any(np.diff(t)<=0):
        raise ValueError('insufficient beat evidence')
    center=1/np.median(np.diff(t))
    impulses=np.zeros(int(seconds*100)+3)
    impulses[np.rint(t*100).astype(int)]=1
    hz,_=peaks(impulses,.01,center*.91,center*1.09)
    # Maximize phase agreement without forcing a BPM or accumulating beat-count errors.
    rate=hz[0]
    per=1/rate
    phase=np.angle(np.mean(np.exp(2j*np.pi*t*rate)))/(2*np.pi)
    errors=wrap(t*rate-phase)*per
    k=np.rint(t*rate-phase).astype(int)
    # Remove a consistent small four-beat groove template but never local clock drift.
    groove=np.array([np.median(errors[k%4==j]) if (k%4==j).sum()>=4 else 0 for j in range(4)])
    adjusted=wrap((errors-np.clip(groove[k%4],-.045,.045))/per)*per
    near=np.diff(t)<1.5*per
    jitter=abs(wrap(np.diff(adjusted)/per)*per)[near]
    if len(jitter)<8:
        raise ValueError('no continuous pulse')
    f,power=peaks(flux,DT,.95,4.5)
    ratios=np.array([.5,1,2])
    harmonic=abs(f[:,None]/rate/ratios-1)
    agree=(harmonic.min(axis=1)<.012)&(power>=.2*power.max())
    good=np.any(agree) and power.max()>1e-5
    grid=abs(adjusted)*1000
    coverage=len(t)*per/seconds
    # A whole beat displacement persists in downbeats even when beat phase wraps.
    regular=float(np.mean(abs(np.diff(down)/per-4)<.25)) if len(down)>1 else 0
    jumps=phase_steps(t,per,adjusted,8)
    bars=phase_steps(down,4*per,wrap(down/(4*per))*4*per,3)
    bars=[item for item in bars if item[1]>.55*per*1000]
    markers,held=warp(t,per,1000*adjusted)
    return dict(bpm=float(rate*60),flux_bpm=float(f[0]*60),pulse_support=bool(good),
                coverage=float(coverage),bar_support=regular,
                uncertain=bool(not good or coverage<.75 or regular<.5),
                grid_p90=float(np.percentile(grid,90)),grid_p50=float(np.median(grid)),
                jitter_ms=float(1000*np.percentile(jitter,85)),groove_ms=(1000*groove).tolist(),
                jumps=jumps,bar_jumps=bars,markers=float(markers),held_ms=held)
