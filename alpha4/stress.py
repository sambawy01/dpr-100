"""Exploratory follow-up to the initial lab. No scoring changes."""
import sys
from pathlib import Path
import numpy as np
from alpha.report import write_csv
from alpha2.score import continuity
from alpha2.separate import SR
from alpha2.sources import interruptions
from .extract import spectrum
from .lab import fixture, score


def mixtures():
    t=np.arange(8*SR)/SR
    # Identical holes in the lead, with a progressively louder continuous bed.
    lead=.12*np.sin(440*2*np.pi*t)
    for i in range(1,8):
        lead[i*SR:i*SR+int(.05*SR)]=0
    for ratio in (0,.25,.5,1,2):
        a=lead+ratio*.12*np.sin(660*2*np.pi*t)
        mag=spectrum(np.column_stack([a,a]).astype('f'))
        obs=interruptions(mag,mag)
        yield dict(bed_to_lead=ratio,dropouts=7,ms=50,frames_above_6dB_pct=obs['gap_pct'],
                   performance=2*continuity(obs),events_over_9dB=len(obs['candidates_s']))


def vibrato():
    t=np.arange(SR*48)/SR
    backing=fixture(400,'loop')
    for f in (470,540,630):
        for cents in (0,20,40):
            freq=f*2**((cents*np.sin(2*np.pi*5*t))/1200)
            lead=.16*np.sin(np.cumsum(freq)*2*np.pi/SR)*np.sin(np.pi*(t%1))**.25
            parts=score(backing+lead.astype('f')[:,None])
            if cents==0:
                first=parts
            yield dict(lead_hz=f,depth_cents=cents,core=sum(parts.values()),
                       delta=sum(parts.values())-sum(first.values()),
                       harmony_change=parts['harmony']-first['harmony'],**parts)


if __name__=='__main__':
    out=Path(sys.argv[1])
    write_csv(out/'masking.csv',list(mixtures()))
    write_csv(out/'vibrato.csv',list(vibrato()))
