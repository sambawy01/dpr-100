"""DPR-100 Alpha 1. Exploratory fixed tolerances for constant-tempo 4/4 vocal mixes."""
from math import isfinite
from statistics import mean

WEIGHTS = dict(timing=20,harmony=15,arrangement=15,signal=15,mix=12,performance=10,editing=13)


def q(error,tolerance,half):
    return 2**(-(max(0.,error-tolerance)/half)**2)


def ramp(x,low,high):
    return min(1.,max(0.,(x-low)/(high-low)))


def arrangement(r):
    # A sustained chord or unchanging loop cannot earn form credit by duration alone.
    variation = ramp(r['section_contrast'],.12,.85)
    return variation*(
        3*ramp(r['duration']*r['active_ratio'],55,135)
        +3*ramp(r['change_count'],0,5)
        +3*ramp(r['recurrence'],.1,.85)
        +2*q(r['repeated_fraction'],.12,.38)
        +2*q(r['end_db'],-25,18)
        +2*q(r['end_sample'],.005,.09))


def scores(r):
    # No filename, target key/tempo, cost or model identity is used.
    timing=(4*q(r['grid_p95'],20,100)+2*r['grid30']
            +3*mean(q(x,.35,1.6) for x in r['allan'].values())
            +3*q(r['phase_jump'],20,65)+2*q(r['drift_ms'],25,125)
            +2*r['meter']+2*ramp(r['coverage'],.48,.94)
            +2*ramp(r['periodicity'],0,.45))
    tonal=(2*q(abs(r['tuning_cents']),6,21)+3*q(r['tuning_p75'],6,14)
           +3*ramp(r['key_focus'],.60,.91)+3*ramp(r['chord_fit'],.50,.83)
           +2*ramp(r['bass_fit'],.23,.75)+2*q(r['chord_flicker'],.035,.11))
    levels=r['band_db']
    # Delivery risks, not confirmed audible clipping. Sharp transients alone are not defects.
    signal=(3*q(r['flat_ppm'],1,100)+3*q(r['true_peak'],0,1)
            +3*q(r['dropout_ms_min'],40,300)+2*q(r['dc_db'],-55,20)
            +2*ramp(levels[5]-levels[3],-42,-20)
            +2*ramp(r['active_ratio'],.55,.96))
    balance=levels[4]-levels[3]
    mix=(3*q(abs(r['plr']-12),3.5,4.5)+2*q(abs(r['dynamics_db']-14),6,8)
         +3*mean(q(-x,.6,3) for x in r['mono_db'][:2])
         +2*mean(q(-x,2,4) for x in r['mono_db'][2:5])
         +2*q(abs(balance+9),6,8))
    performance=(2*ramp(r['ridge_coverage'],.35,.93)+2*ramp(r['ridge_stable'],.15,.65)
                 +2*q(r['ridge_leaps'],.15,.25)+2*q(r['timbre_p95'],.18,.24)
                 +2*q(r['timbre_spikes'],.01,.09))
    editing=(2*q(r['warp_markers_min'],1,10)+2*q(r['warped_p95'],22,50)
             +2*q(r['cut_db'],3,7)+2*q(r['join_db'],3,6)
             +2.5*mean(q(r['transform'][k],1,1.6) for k in ['faster','slower'])
             +2.5*mean(q(r['transform'][k],1,1.6) for k in ['up','down']))
    parts=dict(zip(WEIGHTS,[timing,tonal,arrangement(r),signal,mix,performance,editing],strict=True))
    if not all(isfinite(x) and 0<=x<=WEIGHTS[k]+1e-9 for k,x in parts.items()):
        raise ValueError('invalid score')
    return parts
