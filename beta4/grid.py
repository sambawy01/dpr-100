"""Estimate beat phase and bar anchors independently of scores and identities."""
import numpy as np
from beta3.ensemble import pairs

def energy(p,t,lo,hi):
    idx=np.rint(t*100).astype(int)
    c=np.r_[0,np.cumsum(p,dtype=float)]
    return (c[np.clip(idx+hi,0,len(p))]-c[np.clip(idx+lo,0,len(p))])/(hi-lo)

def phase(t,p,full):
    t=np.asarray(t,float)
    if not np.isfinite(t).all() or np.any(np.diff(t)<=0) or not np.isfinite(p).all():
        raise ValueError('invalid timeline')
    blank=dict(phase='unknown',on=0.,between=0.)
    if len(t)<24:
        return t,blank
    dt=np.diff(t)
    valid=abs(dt/np.median(dt)-1)<.25
    a=t[:-1][valid]
    b=a+dt[valid]/2
    if len(a)<max(20,.75*len(dt)):
        return t,blank
    floor=.01*np.percentile(p,95)+1e-12
    def attacks(q):
        z=q[:,None]+np.arange(-2,3)*.01
        rise=10*np.log10((energy(p,z,1,7)+floor)/(energy(p,z,-7,-1)+floor))
        return rise.max(axis=1)>=2
    on,off=attacks(a),attacks(b)
    def strong(x,y):
        return all(i.mean()>=.70 and i.mean()-j.mean()>=.45
                   for i,j in zip(np.array_split(x,2),np.array_split(y,2)))
    flag='supported' if strong(on,off) else 'unknown'
    if strong(off,on):
        # Preserve jitter and tempo steps. Never replace timestamps with smoothed midpoints.
        shift=np.median(dt)/2
        shifted=t+shift
        good=(shifted+.07<len(p)/100)
        ratio=(energy(full,b,-3,10)+1e-12)/(energy(full,a,-3,10)+1e-12)
        if strong(attacks(a+shift),on) and all(np.median(h)>1.12 for h in np.array_split(ratio,2)):
            flag='shifted'
            t=shifted[good]
        else:
            flag='conflict'
    return t,dict(phase=flag,on=float(on.mean()),between=float(off.mean()))

def bars(t,p,down):
    """Return observed or accent-supported anchors only. Test all rotations."""
    none=dict(meter=None,rotation=None,source='unknown',anchors=[])
    if len(t)<24:
        return none
    dt=np.diff(t)
    ix=np.r_[0,np.cumsum(np.maximum(1,np.rint(dt/np.median(dt)).astype(int)))]
    db=10*np.log10(energy(p,t,-2,17)+1e-12)
    hits,_=pairs(t,down,.07)
    candidates=[]
    for meter in [3,4]:
        for r in range(meter):
            mask=ix%meter==r
            neural=accent=True
            for h in np.array_split(np.arange(len(t)),2):
                votes=np.intersect1d(h,hits)
                neural &= len(votes)>=3 and mask[votes].mean()>=.8 and mask[votes].sum()>=.5*mask[h].sum()
                bins=[db[h[ix[h]%meter==k]] for k in range(meter)]
                if min(map(len,bins))<2:
                    accent=False
                    continue
                med=list(map(np.median,bins))
                accent &= med[r]-max(med[:r]+med[r+1:])>=2
            if neural or accent:
                candidates.append((meter,r,mask,neural,accent))
    if len(candidates)!=1:
        return none
    meter,r,mask,n,a=candidates[0]
    loc=np.flatnonzero(mask) if a else hits[mask[hits]]
    return dict(meter=meter,rotation=r,source='both' if n and a else 'neural' if n else 'accent',
                anchors=t[loc].tolist())

def resolve(raw,low,p,down):
    raw=np.asarray(raw,float)
    t,d=phase(raw,low,p)
    if d['phase']=='shifted' and bars(raw,p,down)['source'] in ('both','accent'):
        t=raw
        d['phase']='conflict'
    b=bars(t,p,down) if d['phase']!='conflict' else dict(meter=None,rotation=None,source='unknown',anchors=[])
    return t,d,b
