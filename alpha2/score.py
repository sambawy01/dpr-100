"""DPR-100 Core Alpha 2, engineering hypotheses for a fixed-clock DAW session."""
import math
from alpha.score import WEIGHTS


def utility(error, half, floor=0):
    """Half credit at floor + half. Floor accounts for measurement resolution."""
    if not math.isfinite(error):
        raise ValueError('nonfinite evidence')
    return 1/(1+(max(0,error-floor)/half)**2)


def structure(clock, signal):
    # Corroboration determines how strongly inferred slips count. Never
    # infer an arrangement fault merely because a section is absent or repeated.
    jump=max((v for _,v in clock['jumps']),default=0)
    bars=len(clock['bar_jumps'])
    reliability=1. if clock['pulse_support'] else .5
    bar_evidence=clock['bar_support']*reliability
    return (6*(1-reliability*(1-utility(jump,90,35)))
            +5*(1-bar_evidence*(1-utility(bars,2)))
            +2*utility(signal['start'],.12,.01)+2*utility(signal['end'],.12,.01))


def continuity(d):
    return 3*utility(d['tail_db'],5)+2*utility(d['gap_pct'],2)


def scores(r):
    c,h,s,m=r['clock'],r['harmony'],r['signal'],r['translation']
    # Keep all tracks, tag disagreements and provide a filtered comparison.
    timing=(9*utility(c['grid_p90'],90,12)+6*utility(c['grid_p50'],45,6)
            +5*utility(c['jitter_ms'],40,12))
    tonal=(5*utility(h['median_cents'],6)+7*utility(h['tail_cents'],18)
           +3*utility(h['jumps_pct'],10))
    integrity=structure(c,s)
    # Only delivery risks, no width/brightness, crest factor or loudness target.
    signal=(6*utility(r['peak'],1.25)+4*utility(10**(r['dc']/20),.003)
            +5*utility(len(s['impulses_s'])*60/r['duration'],2))
    mix=(3*utility(m['tilt_db'],1.5)+4*utility(m['tilt_tail'],2)
         +3*utility(m['cancellation_db'],1)+2*utility(m['severe_pct'],10))
    performance=continuity(r['voice'])+continuity(r['band'])
    editing=(2*utility(c['markers'],12)+2*utility(c['held_ms'],50,18)
             +3*utility(r['cuts']['loss_db'],3)
             +sum(1.5*utility(r['transforms'][k],3)
                  for k in ('up','down','faster','slower')))
    parts=dict(zip(WEIGHTS,[timing,tonal,integrity,signal,mix,performance,editing],strict=True))
    if not all(math.isfinite(v) and 0<=v<=WEIGHTS[k] for k,v in parts.items()):
        raise ValueError('invalid pillar score')
    return parts
