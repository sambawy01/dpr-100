"""Continuity evidence, per-channel attenuation and recurrent cut handling."""
import numpy as np
from alpha5.detect import SR
from alpha6.core import MS, contrast, repeated


def digital(a):
    # Localize runs at sample precision, including cuts shorter than 1 frame.
    # An adjacent active shoulder is required on both sides.
    silent=np.max(np.abs(a),axis=1)<1e-8
    if not silent.any():
        return []
    edges=np.diff(np.r_[0,silent.astype(int),0])
    events=[]
    for i,j in zip(np.flatnonzero(edges==1),np.flatnonzero(edges==-1)):
        if not (4*MS<=j-i<=100*MS and i>=12*MS and j+12*MS<len(a)):
            continue
        def level(s):
            return float(np.sqrt(np.mean(s*s)))
        left,right=a[i-8*MS:i],a[j:j+8*MS]
        l,r=level(left),level(right)
        if min(l,r)>1e-5 and level(left[-MS:])>.1*l and level(right[:MS])>.1*r:
            events.append((round(int(i)/MS),round(int(j-i)/MS),80.))
    return events


def context(a,t,w):
    # Compare dry flanks outside a possible modulation. Avoid the edges.
    lo,hi=t*MS,(t+w)*MS
    if lo<52*MS or hi+52*MS>len(a):
        return None
    y=np.concatenate([a[lo-52*MS:lo-4*MS],a[hi+4*MS:hi+52*MS]]).ravel()
    return y/max(float(np.linalg.norm(y)),1e-10)


def same_phrase(a,events,train):
    # Evidence of a repeated phrase requires waveform agreement, not just timing.
    echoes=set()
    clips={}
    for i in sorted(train):
        t,w,_,channel,_=events[i]
        c=context(a,t,w)
        if c is None:
            continue
        for j in reversed(clips):
            u,v,_,other,_=events[j]
            if t-u>8000:
                break
            if other==channel and abs(v-w)<=2 and float(c@clips[j])>.93:
                echoes.update([j,i])
                break
        clips[i]=c
    return echoes


def candidates(a):
    # Search single channels too. Stronger channel evidence supersedes one
    # broadband candidate, but a joint digital interruption has priority.
    both=[(*e,'both',False) for e in contrast(a)]
    exact=[(*e,'both',True) for e in digital(a)]
    single=[]
    for i in (0,1):
        ch=a[:,i:i+1]
        if np.max(np.abs(ch))<1e-6 or np.percentile(abs(ch[::MS]),95)<1e-6:
            continue
        # A completely silent side carries no independent evidence.
        mono=np.repeat(ch,2,axis=1)
        frame=mono[:len(mono)//MS*MS].reshape(-1,2*MS)
        if np.percentile(np.mean(frame**2,axis=1),95)<1e-12:
            continue
        single.extend((*e,'LR'[i],True) for e in digital(ch))
        for t,w,d in contrast(mono):
            other=a[:,1-i]
            l,r=t*MS,(t+w)*MS
            pre=np.mean(other[l-8*MS:l]**2)
            post=np.mean(other[r:r+8*MS]**2)
            center=np.mean(other[l:r]**2)
            # Require continuing audio on the other channel.
            if d>=10 and min(pre,post)>1e-12 and center>=.5*min(pre,post):
                single.append((t,w,d,'LR'[i],False))
    unique=[]
    for row in sorted(exact+both+single,key=lambda e:(e[4],e[2],e[3]=='both'),reverse=True):
        if not any(abs(row[0]-other[0])<max(12,other[1],row[1]) for other in unique):
            unique.append(row)
    return sorted(unique)


def smooth_cycles(a,events,train):
    """Identify sustained, evenly cycling fades on both sides of the valleys."""
    if len(train)<8:
        return set()
    fades=set()
    for i in train:
        t,w,_,_,digital_cut=events[i]
        l,r=t*MS,(t+w)*MS
        if digital_cut or l<24*MS or r+24*MS>len(a):
            continue
        def energy(x):
            return np.mean(x*x)
        # Outside the valley itself. A hard splice usually has an active lip.
        if (energy(a[l-4*MS:l]) < .2*energy(a[l-24*MS:l-12*MS]) and
            energy(a[r:r+4*MS]) < .2*energy(a[r+12*MS:r+24*MS])):
            fades.add(i)
    times=np.array([e[0] for e in events])
    protected=set(fades)
    # Bridge occasional transients within a run of repeated envelope minima.
    for i in range(len(events)-7):
        group=range(i,i+8)
        steps=np.diff(times[i:i+8])
        if (np.ptp(steps)<=max(12,.05*np.median(steps))
                and sum(j in fades for j in group)>=6):
            protected.update(j for j in group if j in train and not events[j][4])
    return protected


def continuity(a,narrow):
    events=candidates(a)
    train=repeated([e[0] for e in events])
    echoes=same_phrase(a,events,train)
    smooth=smooth_cycles(a,events,train)
    records=[]
    for i,(t,w,d,ch,exact) in enumerate(events):
        # Linear depth above the floor. Repeated low-contrast valleys remain
        # ambiguous. Deep dropouts over a changing bed retain their cost.
        raw=min(1,(d-8)/24)*min(1,(w/10)**.5)*(.5 if ch!='both' else 1.)
        ambiguous=i in train and (d<16 or i in echoes or i in smooth)
        units=0. if ambiguous else raw
        records.append(dict(ms=t,width=w,depth=d,channel=ch,digital=exact,
                            train=i in train,echo=i in echoes,fade=i in smooth,raw=raw,units=units))
    isolated=[int(t) for t in narrow if all(abs(t-e[0])>90 for e in events)]
    def score(policy):
        rate=(sum(policy(r) for r in records)+.5*len(isolated))*60*SR/len(a)
        return 10/(1+rate/6)
    return dict(events=records,narrow=isolated,performance=score(lambda r:r['units']),
                include_all=score(lambda r:r['raw']),
                omit_trains=score(lambda r:0 if r['train'] else r['raw']),
                joint_only=score(lambda r:r['units'] if r['channel']=='both' else 0))
