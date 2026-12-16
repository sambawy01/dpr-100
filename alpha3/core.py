"""Operation-calibrated Core. No time claims are inferred from edit counts."""
import copy
import numpy as np
from alpha2.score import scores


def grid_trials(t,c):
    # Map a continuous clock after preserving the estimated repeating groove.
    # Fit every second observation. No local map may change speed by >10%.
    t=np.asarray(t)
    period=60/c['bpm']
    phase=np.angle(np.exp(2j*np.pi*t/period).mean())/(2*np.pi)
    k=np.rint(t/period-phase).astype(int)
    groove=np.clip(np.array(c['groove_ms'])/1000,-.045,.045)
    residual=(t-(k+phase)*period-groove[k%4])*1000
    if np.any(np.diff(k)<=0) or c['uncertain']:
        return []
    train=np.arange(0,len(t),2)
    test=np.arange(1,train[-1],2)
    trials=[]
    for tol in [65,45,30,20]:
        points=[0,train[-1]]
        while True:
            off=np.interp(t,t[points],residual[points])
            delta=abs(residual-off)
            j=train[np.argmax(delta[train])]
            if delta[j]<=tol or len(points)>=60:
                break
            points.append(int(j))
            points.sort()
        stretch=np.diff(residual[points])/1000/np.diff(t[points])
        if np.max(abs(stretch))>.10 or delta[train].max()>tol:
            continue
        med,p90=np.percentile(delta[test],[50,90])
        trials.append(dict(tolerance=tol,actions=len(points),median=med,p90=p90,
                           max_stretch=float(np.max(abs(stretch))),
                           anchors=[[round(float(t[p]),4),round(float(residual[p]),3)] for p in points]))
    return trials


def calibration():
    # Reference task: a 150 s session with a 100 ms triangular drift every 4 bars.
    # A task at this workload consumes half of the 20-point timing budget.
    samples=[]
    for bpm in (86,92,106,118,124,136):
        t=np.arange(0,150,60/bpm)
        for depth in (.06,.1,.14):
            lag=depth*(1-abs((np.arange(len(t))%32)/16-1))
            clock=dict(bpm=bpm,groove_ms=[0]*4,uncertain=False)
            trial=next(x for x in grid_trials(t+lag,clock) if x['tolerance']==30)
            samples.append(dict(bpm=bpm,depth_ms=round(depth*1000),actions=trial['actions'],
                                residual_ms=round(trial['p90'],4)))
    return 10/float(np.median([x['actions'] for x in samples if x['depth_ms']==100])),samples


def best(r,t,measure,price):
    raw=scores(r)
    cost=raw.copy()
    steps={'wave':0,'warp':0,'side':0}
    # Evaluate actual rendered edges and DC, with peak recomputed after changes.
    w=measure['waveform']
    post=copy.deepcopy(r)
    post.update(peak=w['peak_after'],dc=w['dc_after'])
    post['signal'].update(start=w['start_after'],end=w['end_after'])
    new=scores(post)
    sig_cost=price*(int(w['dc_removed'])+int(w['gain_db']!=0))
    edge_cost=price*len(w['edges'])
    if new['signal']+new['arrangement']-sig_cost-edge_cost>raw['signal']+raw['arrangement']:
        cost['signal']=new['signal']-sig_cost
        cost['arrangement']=new['arrangement']-edge_cost
        steps['wave']=w['actions']
    # M/S crossover, band and amount. Charge for collateral stereo power loss.
    side=None
    for trial in measure['side']:
        corrected=scores(dict(r,translation=trial['measured']))['mix']
        result=corrected-3*price-12*max(0,trial['energy_fraction'])
        if result>cost['mix']:
            cost['mix']=result
            side=trial
            steps['side']=3
    # Keep the original jitter and hand-editability terms. Only persistent
    # grid displacement can recover points on withheld beats.
    warp=None
    clock=r['clock']
    for trial in grid_trials(t,clock):
        fixed=dict(clock,grid_p50=trial['median'],grid_p90=trial['p90'])
        result=scores(dict(r,clock=fixed))['timing']-trial['actions']*price
        if result>cost['timing']:
            cost['timing']=result
            warp=trial
            steps['warp']=trial['actions']
    return cost,dict(steps=steps,wave_trial=w,warp=warp,side=side)
