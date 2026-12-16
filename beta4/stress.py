"""Component challenges with a supplied pulse. No tracker or corpus labels."""
import numpy as np
from pathlib import Path
from .features import frames
from .grid import resolve
from beta3.ensemble import f1
from alpha.report import write_csv

def trials():
    for meter in (3,4):
        for rotation in range(meter):
            for bpm in (96,144):
                t=.25+np.arange(60)*60/bpm
                for case in ['pickup','even','offbass','dominant_offbass','wrong_phase']:
                    x=np.zeros(round((t[-1]+1)*6000))
                    u=np.arange(960)/6000
                    def tone(sec,f,amp):
                        i=round(sec*6000)
                        x[i:i+len(u)]+=amp*np.sin(2*np.pi*f*u)*np.exp(-23*u)
                    for k,sec in enumerate(t):
                        a=1 if case=='even' or k%meter==rotation else .6
                        tone(sec,330,a)
                        if 'offbass' in case:
                            tone(sec+30/bpm,61,1.4 if case.startswith('dominant') else .3)
                        else:
                            tone(sec,61,a)
                    grid=t+30/bpm if case=='wrong_phase' else t
                    pred,d,b=resolve(grid,*frames(x),[])
                    yield dict(case=case,bpm=bpm,meter=meter,rotation=rotation,phase=d['phase'],
                        beat=f1(pred,t,.07),bar=None if case=='even' else f1(b['anchors'],t[rotation::meter],.07),
                        anchors=len(b['anchors']))
if __name__=='__main__':
    write_csv(Path('beta4/results/stress.csv'),list(trials()))
