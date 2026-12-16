"""A conservative tempo-map alternative to the single DAW clock."""
import numpy as np
from .replay import fixed


def score(times,c):
    t=np.asarray(times,float)
    if len(t)<24 or not np.isfinite(t).all() or np.any(np.diff(t)<=0):
        raise ValueError('invalid beat sequence')
    old=fixed(c)
    period=60/c['bpm']
    dt=np.diff(t)
    # Only evaluate interiors of 17-beat runs with plausible intervals.
    windows=np.lib.stride_tricks.sliding_window_view(t,17)
    intervals=np.diff(windows)
    usable=np.all((intervals>.6*period)&(intervals<1.4*period),axis=1)
    # Fit local period from paired observations eight beats apart, excluding center.
    slopes=(windows[:,9:16]-windows[:,1:8])/8
    rate=np.median(slopes,axis=1)
    # Predict center from symmetric pairs at matching four-beat groove phases.
    forecast=(windows[:,4]+windows[:,12])/2
    errors=abs(forecast-windows[:,8])*1000
    support=usable.sum()/len(t)
    spread=p50=p90=local=None
    if usable.sum()>=24:
        spread=float(np.ptp(np.percentile(rate[usable],[10,90]))/period)
        p50,p90=np.percentile(errors[usable],[50,90])
        local=fixed(dict(c,grid_p50=p50,grid_p90=p90))
    # Isolated phase steps have a long/short interval relative to the same
    # groove phase in nearby bars. Leave the fixed penalty in place.
    d=np.lib.stride_tricks.sliding_window_view(dt,17)
    peers=d[:,[0,4,12,16]]
    typical=np.median(peers,axis=1)
    jump=(abs(d[:,8]-typical)>.0800001)&(np.ptp(peers,axis=1)<.055)
    # Missing beats are ambiguous. Test the phase of their return separately.
    gap=dt>1.4*period
    gap_shift=np.zeros(len(dt),dtype=bool)
    # Consecutive missed detections can split one slip over several intervals.
    starts=np.flatnonzero(gap & ~np.r_[False,gap[:-1]])
    ends=np.flatnonzero(gap & ~np.r_[gap[1:],False])+1
    for i,j in zip(starts,ends):
        # Estimate expected elapsed time from adjacent single intervals.
        near=dt[max(0,i-8):j+8]
        neighbors=near[(near>.6*period)&(near<1.4*period)]
        if len(neighbors)<6:
            continue  # Already excluded from the supported windows.
        nearby=np.median(neighbors)
        elapsed=t[j]-t[i]
        count=round(elapsed/nearby)
        if count>4:
            nearby=period  # Avoid compounding local quantization over long gaps.
            count=round(elapsed/period)
        gap_shift[i]=abs(elapsed-count*nearby)>.08+1e-8
    abrupt=int(np.sum(jump & ~gap[8:-8])+gap_shift.sum())
    if spread is None or usable.mean()<.65 or c['coverage']<.75:
        reason='insufficient_support'
    elif spread<.015:
        reason='steady'
    elif abrupt:
        reason='discontinuity'
    elif p90>45 or c['jitter_ms']>55:
        reason='irregular'
    elif local<=old:
        reason='fixed_preferred'
    else:
        reason='adaptive'
    # Keep jitter and part of the global grid cost even for coherent motion.
    weight=.75*support if reason=='adaptive' else 0.
    return dict(fixed=old,adaptive=old+weight*((local or 0)-old),decision=reason,
                support=support,spread=spread,local_p50=p50,local_p90=p90,
                local=local,abrupt=abrupt,weight=weight)
