"""Deterministic, known-grid audio experiments. No learned source masks."""
import sys
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
from scipy.signal.windows import hann
from scipy.fft import rfft
from alpha.features import RATE, transformations
from alpha.report import write_csv
from alpha2.separate import N, SR, HOP, BANDS
from alpha2.extract import faults, cuts
from alpha2.sources import translation, interruptions, instability
from alpha2.clock import analyze
from alpha3.core import calibration, best
from alpha3.repairs import physical, side_trials, db
from .extract import direct, spectrum

CASES=('loop','progression','evolving','swing','sparse','dense','wide','quiet','room','saturation')
MARGIN=2.


def fixture(root,case):
    """24 bars, 120 BPM, with a repeating two-bar motif."""
    if case not in CASES:
        raise ValueError(case)
    t=np.arange(SR*48)/SR
    phase=t%2
    ratio=2**(np.take([0,-3,5,7],(t//2).astype(int)%4)/12) if case=='progression' else 1
    angle=2*np.pi*root*phase*ratio
    envelope=np.minimum(1,np.minimum(phase,2-phase)*30)
    chord=sum(np.sin(f*angle) for f in (1,1.25,1.5))*envelope
    bass=np.sin(angle/4)*envelope
    if case=='dense':
        chord+=.6*envelope*(np.sin(angle*2)+np.sin(angle*3))
    if case=='evolving':
        chord*=1+.4*np.sin(2*np.pi*t/16)
    kick=np.sin(2*np.pi*72*(t%.5))*np.exp(-24*(t%.5))
    pos=(t-.25-(.07 if case=='swing' else 0))%.5
    hat=np.sin(2*np.pi*3300*pos)*np.exp(-64*pos)
    dry=.065*chord+.12*bass+.24*kick+(.0 if case=='sparse' else .06)*hat
    if case=='room':
        for length in (.067,.091,.15):
            dry+=.12*np.roll(dry,int(length*SR))
    if case=='saturation':
        dry=.35*np.tanh(4*dry)
    side=.04*np.sin(2*angle)*envelope if case=='wide' else 0
    audio=np.column_stack([dry+side,dry-side]).astype('f')
    audio*=.1 if case=='quiet' else 1.
    for edge in (audio,audio[::-1]):
        edge[:512]*=np.linspace(0,1,512)[:,None]
    return audio


def bands(a):
    frames=np.lib.stride_tricks.sliding_window_view(
        np.pad(a,((N//2,N//2),(0,0))),N,axis=0)[::HOP]
    freq=rfft(frames*hann(N,sym=False).astype('f'))
    edges=np.rint(np.array(BANDS)*N/SR).astype(int)
    def pool(p):
        return np.add.reduceat(p,edges,axis=1)[:,:-1]
    return pool(np.mean(abs(freq)**2,axis=1)),pool(abs(freq.mean(axis=1))**2)


def score(a):
    t=np.arange(0,48,.5)
    r=direct(spectrum(a),dict(beat_times=t,downbeat_times=t[::4]),48)
    stereo,mono=bands(a)
    peak=db(max(np.max(abs(resample_poly(x,4,1))) for x in a.T))
    r.update(duration=48,peak=peak,dc=db(abs(a.mean(axis=0,dtype=float)).max()),
             translation=translation(stereo,mono),signal=faults(a,SR),
             cuts=cuts(a,SR,t[::4]),transforms=transformations(resample_poly(a.mean(axis=1),RATE,SR)))
    trials=dict(waveform=physical(a,SR,peak),side=side_trials(stereo,mono))
    return best(r,t,trials,calibration()[0])[0]


def pairs():
    for root in (352,400,440):
        base=score(fixture(root,'loop'))
        for case in CASES[1:]:
            alt=score(fixture(root,case))
            delta={k:alt[k]-base[k] for k in base}
            yield dict(root=root,case=case,baseline=sum(base.values()),variant=sum(alt.values()),
                       delta=sum(delta.values()),within=int(abs(sum(delta.values()))<=MARGIN),
                       largest=max(delta,key=lambda k:abs(delta[k])),**delta)


def defects():
    """Probe individual estimators against known signals, including zero dose."""
    t=np.arange(8*SR)/SR
    beats=np.arange(0,48,.5)
    jitter=np.random.default_rng(914).uniform(-1,1,len(beats))
    jitter[0]=0
    for dose in (0,1,2,3,4,5):
        hz=440*2**((dose*8*np.sin(2*np.pi*5*t))/1200)
        y=.2*np.sin(np.cumsum(hz)*2*np.pi/SR)
        mono=np.column_stack([y,y]).astype('f')
        yield ('pitch_modulation_cents',dose*8,'tail_curvature_cents',instability(spectrum(mono))['tail_cents'])
        tone=.2*np.sin(2*np.pi*440*t)
        a=np.column_stack([tone,tone]).astype('f')
        dc=dose*.001
        yield ('dc_linear',dc,'dc_linear',10**(physical(a+dc,SR,-13)['dc_before']/20))
        delayed=a.copy()
        delayed[:,1]=.2*np.sin(2*np.pi*440*t+np.pi*dose/5)
        yield ('phase_deg',36*dose,'cancellation_db',translation(*bands(delayed))['cancellation_db'])
        times=beats+.016*dose*jitter
        c=analyze(times,times[::4],np.zeros(2068),48)
        yield ('beat_jitter_bound_ms',16*dose,'grid_p90_ms',c['grid_p90'])
        g=a.copy()
        for i in range(1,8):
            g[i*SR:i*SR+int(.01*dose*SR)]=0
        mag=spectrum(g)
        yield ('dropout_ms',10*dose,'gap_pct',interruptions(mag,mag)['gap_pct'])
        for i in range(dose):
            a[(1+i)*SR]+=.65
        yield ('impulses',dose,'events',len(faults(a,SR)['impulses_s']))


if __name__=='__main__':
    out=Path(sys.argv[1])
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'defects.csv',[dict(defect=k,dose=d,metric=m,reading=v) for k,d,m,v in defects()])
    write_csv(out/'neutrality.csv',list(pairs()))
