import numpy as np
from scipy import signal, ndimage
from .features import normalize, db, RATE
from pilot.timing import return_error_ms


def timing(logits, mel):
    # Independently measure onset periodicity from positive mel flux.
    flux = np.maximum(np.diff(mel,axis=0),0).mean(axis=1)
    flux -= flux.mean()
    ac = signal.correlate(flux,flux,method='fft')[len(flux)-1:]
    ac /= max(ac[0],1e-8)
    neural = signal.find_peaks(logits[0],height=0,distance=12)[0]
    down = signal.find_peaks(logits[1],height=0,distance=38)[0]
    if len(neural)<16:
        raise ValueError('insufficient beat evidence')
    times = neural/50
    intervals = np.diff(times)
    initial = np.median(intervals)
    # Estimated indices bridge gaps. Whole-beat slips across silence remain ambiguous.
    indices = np.r_[0,np.cumsum(np.maximum(1,np.rint(intervals/initial)).astype(int))]
    spans = (times[8:]-times[:-8])/(indices[8:]-indices[:-8])
    period = np.median(spans)
    regular = abs(spans-period)<.08*period
    # Spans crossing a break would absorb part of the return offset.
    contiguous = regular & (indices[8:]-indices[:-8]==8)
    period = np.mean(spans[contiguous]) if contiguous.sum()>=4 else period
    residual = times-indices*period
    err = 1000*(residual-np.median(residual))
    # Phase against one clock, with no local refit.
    lag = int(round(period*50))
    evidence = max(ac[max(1,lag-1):lag+2])
    flux_lag = np.argmax(ac[15:46])+15
    bar_dev = {}
    for scale in [1,2,4,8,16]:
        step=4*scale
        ix=np.arange(0,len(times),step)
        tempo=60*np.diff(indices[ix])/np.diff(times[ix])
        if len(tempo)>=2:
            bar_dev[str(scale)] = float(np.sqrt(.5*np.mean(np.diff(tempo)**2)))
    # Detect low percussive energy followed by a return, plus gaps in the tracker.
    energy = ndimage.uniform_filter1d(mel[:,:35].mean(axis=1),50)
    env = energy[neural]
    threshold = np.percentile(env,75)-1
    transitions = []
    for i in range(4,len(times)-3):
        if (indices[i]-indices[i-1]>=3 or
            (env[i-1]<threshold<=env[i] and max(env[i-4:i])<threshold)):
            shift = return_error_ms(times,indices,60/period,indices[i])
            transitions.append([round(float(times[i]),3), round(shift,2)])
    # Across all windows, include songs where a drumless bridge wasn't detected.
    rolls = ndimage.median_filter(err,5)
    jumps = np.abs(rolls[4:]-rolls[:-4])
    phase_jump=max([float(np.percentile(jumps,98))]+[abs(j) for _,j in transitions])
    down_idx = np.abs(down[:,None]-neural).argmin(axis=1)
    meter = float(np.mean(np.diff(indices[down_idx])==4)) if len(down)>1 else 0.
    coverage = len(times)*period/(len(mel)/50)
    # Greedy anchor insertion on alternating beats, evaluate the rest.
    train=np.arange(0,len(indices),2)
    test=np.arange(1,train[-1],2)
    anchors=[0,train[-1]]
    for _ in range(len(train)):
        pred = np.interp(indices,indices[anchors],err[anchors])
        diff = np.abs(pred-err)
        if max(diff[train])<=30:
            break
        anchors.append(int(train[np.argmax(diff[train])]))
        anchors.sort()
    result=dict(bpm=float(60/period),onset_bpm=float(3000/flux_lag),
        periodicity=float(evidence),meter=meter,coverage=float(coverage),
        grid_p95=float(np.percentile(abs(err),95)),grid30=float(np.mean(abs(err)<=30)),
        allan=bar_dev,return_events=transitions,phase_jump=phase_jump,
        drift_ms=float(abs(np.median(err[:8])-np.median(err[-8:]))),
        warp_markers_min=(len(anchors)-2)*3000/len(mel),
        warped_p95=float(np.percentile(diff[test],95)),
        beat_times=times.tolist(),downbeat_times=(down/50).tolist())
    return result


def form(mel,ch,bpm):
    # Four-bar windows on the inferred clock. Harmonic and timbral development.
    n = int(len(mel)/50*bpm/960)
    if n<5:
        raise ValueError('insufficient phrases')
    blocks=np.array_split(mel,n)
    timbre=np.array([b.mean(axis=0).reshape(16,8).mean(axis=1) for b in blocks])
    rhythm=np.array([np.std(np.diff(b,axis=0),axis=0).reshape(16,8).mean(axis=1) for b in blocks])
    chroma=np.array([b.mean(axis=0) for b in np.array_split(ch,n)])
    z=np.hstack([timbre,3*rhythm,4*chroma])
    distance=np.sqrt(np.mean((z[:,None]-z)**2,axis=2))
    adj=np.diag(distance,1)
    src,dst=np.triu_indices(n,3)
    contrast=np.array([np.max(distance[i,i:j])-distance[i,j] for i,j in zip(src,dst)])
    # Local changes in timbre at 100 ms resolution.
    blocks=mel[:len(mel)//5*5].reshape(-1,5,16,8).mean(axis=(1,3))
    delta=np.linalg.norm(np.diff(normalize(blocks),axis=0),axis=1)
    changes=signal.find_peaks(adj,height=.35,distance=2)[0]+1
    return dict(section_contrast=float(np.percentile(distance,75)),
                change_count=len(changes),candidate_seconds=(changes*len(mel)/(50*n)).tolist(),
                recurrence=float(np.percentile(contrast,90)),
                repeated_fraction=float(np.mean(adj<.2)),
                timbre_p95=float(np.percentile(delta,95)),timbre_spikes=float(np.mean(delta>.35)),
                flux=float(np.mean(rhythm)))


def edits(x,r):
    # Trials at neural downbeats, 8-bar loops and 8-bar deletions.
    beats=np.array(r['downbeat_times'])
    if len(beats)<10:
        beats=np.array(r['beat_times'])[::4]
    seams=[]
    for a,b in zip(beats[:-8],beats[8:]):
        i,j=int(a*RATE),int(b*RATE)
        if i<RATE//4 or j+RATE//4>=len(x):
            continue
        for pre,post in [(j,i),(i,j)]:
            before=x[pre-2400:pre]
            after=x[post:post+2400]
            # Direct cut level mismatch and equal-power 20 ms join near zero crossing.
            p=db(np.mean(before**2))
            q=db(np.mean(after**2))
            angle=np.linspace(0,np.pi/2,240)
            join=before[-240:]*np.cos(angle)+after[:240]*np.sin(angle)
            loss=abs(db(np.mean(join**2))-.5*(p+q))
            seams.append([abs(p-q),loss])
    if not seams:
        raise ValueError('insufficient edit trials')
    return dict(cuts=len(seams),cut_db=float(np.percentile(np.array(seams)[:,0],75)),
                join_db=float(np.percentile(np.array(seams)[:,1],75)))
