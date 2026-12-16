"""Independent measurements of delivered audio. No model or brief input."""
import subprocess
import numpy as np
from scipy import signal, fft, ndimage

RATE = 12000


def db(x):
    return 10*np.log10(np.maximum(x,1e-15))


def normalize(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)


def frames(x,n,hop):
    return np.lib.stride_tricks.sliding_window_view(x,n)[::hop]


def spectral(x,n,hop):
    return np.abs(fft.rfft(frames(x,n,hop)*np.hanning(n).astype('f'),axis=-1))


def read(path):
    raw = subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(path),
                                   '-f','f32le','-ac','2','-'])
    a = np.frombuffer(raw,'<f4').reshape(-1,2)
    if not np.all(np.isfinite(a)) or np.max(np.abs(a)) < 1e-5:
        raise ValueError('invalid or silent delivery')
    return a


def physical(a,sr):
    # Native-channel file safety, 20 ms envelope and inter-channel correlation.
    peak = np.max(np.abs(a))
    step = sr//50
    b = a[:len(a)//step*step].reshape(-1,step,2)
    power = np.einsum('ijk,ijk->i',b,b)/(2*step)
    env = db(power)
    active = env > np.percentile(env,95)-35
    if active.sum() < 100:
        raise ValueError('insufficient active audio')
    silent = env < max(-85,np.percentile(env,95)-65)
    holes = silent & ndimage.maximum_filter1d(active,11)
    holes[:10]=holes[-10:]=False
    # Restrict to dropouts flanked on both sides by active signal.
    holes &= (ndimage.maximum_filter1d(active,21,origin=10) &
              ndimage.maximum_filter1d(active,21,origin=-10))
    flat = 0
    clicks = 0
    for c in a.T:
        d = np.diff(c)
        flat += np.count_nonzero((np.abs(d)<1e-6)&(np.abs(c[1:])>.98))
        jump = np.max(np.abs(d[:len(d)//step*step].reshape(-1,step)),axis=1)
        clicks += np.count_nonzero(jump > np.maximum(.2,7*ndimage.median_filter(jump,11)))
    # Spectra averaged in ~93 ms blocks. Analyze L/R independently, then mid.
    bands = (20,60,120,250,2000,8000,16000,20000)
    spec = fft.rfft(a[:len(a)//4096*4096].reshape(-1,4096,2)*
                     np.hanning(4096).astype('f')[None,:,None],axis=1)
    freqs = fft.rfftfreq(4096,1/sr)
    total = np.square(abs(spec)).mean(axis=2)
    mid = np.square(abs(spec.mean(axis=2)))
    loss, levels = [], []
    for lo,hi in zip(bands,bands[1:]):
        sl = slice(*np.searchsorted(freqs,[lo,hi]))
        p = total[:,sl].sum(axis=1)
        loss.append(float(db((mid[:,sl].sum()+1e-8)/(p.sum()+1e-8))))
        levels.append(float(db(p.mean())))
    # BS.1770 K weighting at 48 kHz, stereo gating and 4x interpolation from v2.
    from dpr100 import itu_bs1770_lufs_and_true_peak
    lufs,tp,plr = itu_bs1770_lufs_and_true_peak(a,sr)
    return dict(duration=len(a)/sr,lufs=lufs,true_peak=tp,plr=plr,
                sample_peak=float(db(peak**2)),dc_db=float(db(np.max(abs(a.mean(axis=0,dtype='d')))**2)),
                flat_ppm=1e6*flat/a.size,clicks_min=30*sr*clicks/len(a),
                dropout_ms_min=1200*int(holes.sum())*sr/len(a),
                mono_db=loss,band_db=levels,active_ratio=float(active.mean()),
                dynamics_db=float(np.ptp(np.percentile(env[active],[10,95]))),
                end_db=float(env[-1]-np.percentile(env[active],95)),
                end_sample=float(np.max(abs(a[-1]))))


def tonal(x):
    # Resolve spectral peaks to fractional bins then circularly pool tuning.
    n=4096
    mag=spectral(x,n,1200)[:,:1200]
    hz=RATE/n
    r,b=np.where((mag[:,1:-1]>mag[:,:-2])&(mag[:,1:-1]>=mag[:,2:])&
                 (mag[:,1:-1]>.06*mag.max(axis=1,keepdims=True)))
    b+=1
    l,c,h=np.log(mag[r,b-1]+1e-10),np.log(mag[r,b]+1e-10),np.log(mag[r,b+1]+1e-10)
    freq=hz*(b+.5*(l-h)/np.minimum(l-2*c+h,-1e-7))
    notes=69+12*np.log2(freq/440)
    w=np.sqrt(mag[r,b])
    sel=(freq>=65)&(freq<=1600)
    tuning=w[sel]*np.exp(2j*np.pi*notes[sel])
    offset=np.angle(tuning.sum())/(2*np.pi)
    count=len(mag)//5
    idx=r//5
    def chroma(low,high):
        use=(freq>=low)&(freq<high)&(idx<count)
        vec=np.zeros((count,12))
        np.add.at(vec,(idx[use],np.rint(notes[use]-offset).astype(int)%12),w[use])
        return normalize(vec)
    ch=chroma(80,1750)
    bass=chroma(45,180)
    local=np.zeros(count+1,complex)
    np.add.at(local,idx[sel],tuning)
    delta=np.angle(local[:count]*np.exp(-2j*np.pi*offset))*100/(2*np.pi)
    voiced=np.abs(local[:count])>np.median(abs(local))*.3
    if voiced.sum()<10:
        raise ValueError('no reliable pitched activity')
    major=np.array([0,4,7])
    templates=np.array([np.isin(np.arange(12),(root+major+[0,k,0])%12)
                        for root in range(12) for k in (0,-1)],float)
    scores=ch@normalize(templates).T
    best=scores.argmax(axis=1)
    scales=np.array([np.isin(np.arange(12),(root+np.array(scale))%12)
                     for root in range(12) for scale in ([0,2,4,5,7,9,11],[0,2,3,5,7,8,10])])
    energy=ch**2
    key=energy.mean(axis=0)@scales.T
    # Predominant melodic ridge from harmonic summation in the vocal register.
    f0=110*2**(np.arange(144)/48)
    salience=sum(mag[:,np.rint(f0*i/hz).astype(int)]/i for i in range(1,4))
    ridge=salience.argmax(axis=1)
    confident=(salience.max(axis=1)>2.4*salience.mean(axis=1))&(mag.max(axis=1)>.05*np.median(mag.max(axis=1)))
    pairs=confident[1:]&confident[:-1]
    if pairs.sum()<10:
        raise ValueError('no reliable melodic evidence')
    jumps=np.abs(np.diff(ridge))/4
    return ch,dict(tuning_cents=float(offset*100),tuning_p75=float(np.percentile(abs(delta[voiced]),75)),
        chord_fit=float(scores.max(axis=1)[voiced].mean()),key_focus=float(key.max()),
        bass_fit=float(np.sum(bass**2*templates[best],axis=1)[voiced].mean()),
        chord_flicker=float(np.mean((best[2:]==best[:-2])&(best[1:-1]!=best[2:]))),
        ridge_coverage=float(np.mean(confident)),ridge_leaps=float(np.mean(jumps[pairs]>7)),
        ridge_stable=float(np.mean(jumps[pairs]<=.75)))


def transformations(x):
    # Four real transforms on the same three excerpts, evaluated inside each
    # region to avoid splice edges. Compare envelopes at mapped times and Hz.
    samples=np.concatenate([x[int(len(x)*p)-2*RATE:int(len(x)*p)+2*RATE]
                            for p in (.2,.5,.8)]).astype('<f4')
    def bands(y,ratio):
        s=spectral(y,1024,240)
        hz=fft.rfftfreq(1024,1/RATE)
        edges=np.searchsorted(hz,ratio*np.geomspace(80,4700,17))
        return db(np.stack([np.sum(s[:,a:b]**2,axis=1) for a,b in zip(edges,edges[1:])],axis=1))
    ref=bands(samples,1.)
    valid=(np.arange(len(ref))%200>20)&(np.arange(len(ref))%200<175)
    strong=ref>np.max(ref,axis=1,keepdims=True)-35
    results={}
    for name,tempo,pitch in [('faster',1.05,1.),('slower',.95,1.),
                             ('up',1.,2**(2/12)),('down',1.,2**(-2/12))]:
        buf=subprocess.check_output(['ffmpeg','-v','error','-f','f32le','-ac','1','-ar',str(RATE),
            '-i','-','-af',f'rubberband=tempo={tempo}:pitch={pitch}','-f','f32le','-'],input=samples.tobytes())
        shift=bands(np.frombuffer(buf,'<f4'),pitch)
        ix=np.rint(np.arange(len(ref))/tempo).astype(int)
        if ix[valid].max()+2>=len(shift):
            raise ValueError('transform too short')
        # Allow one common processor latency, +/- 100 ms.
        diffs=[]
        for lag in range(-5,6):
            delta=shift[np.clip(ix+lag,0,len(shift)-1)]-ref
            values=delta[valid[:,None]&strong]
            diffs.append(np.mean(np.abs(values-np.median(values))))
        results[name]=float(min(diffs))
    return results
