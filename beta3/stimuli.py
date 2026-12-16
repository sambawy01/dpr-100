"""Additional audio probes with explicit event labels and no source recordings."""
import numpy as np


def render(bpm,meter,texture,case):
    sr=44100
    k=np.arange(48)
    t=.3+k*60/bpm
    if case=='step':
        t[24:]+=.14
    elif case=='ramp':
        t=.3+(t-.3)*(.94+.06*k/48)
    elif case!='fixed':
        raise ValueError(case)
    x=np.zeros(int((t[-1]+.65)*sr),dtype='f')
    rng=np.random.default_rng(3100+bpm+meter)
    u=np.arange(int(.29*sr))/sr
    for i,sec in enumerate(t):
        n=round(sec*sr)
        f=196*2**([0,5,7,3][i//meter%4]/12)
        accent=1 if i%meter==0 else .63
        chord=sum(np.sin(2*np.pi*f*q*u) for q in [1,1.25,1.5])
        if texture=='drums':
            y=.17*chord*np.exp(-12*u)+.55*np.sin(2*np.pi*(52*u+1-np.exp(-32*u)))*np.exp(-18*u)
            y+=.09*rng.normal(size=len(u))*np.exp(-75*u)
        else:
            y=.25*chord*np.sin(np.pi*u/.29)**2*np.exp(-2*u)
        x[n:n+len(u)]+=accent*y
    return x,t


def designs():
    for bpm in (84,108,132,156):
        for meter in (3,4):
            for texture in ('drums','soft'):
                for case in ('fixed','step','ramp'):
                    yield bpm,meter,texture,case
