if __name__!="__main__":
    import numpy as np
    from beta3.stimuli import render,designs

def examples():
    for design in designs():
        x,t=render(*design)
        for variant in ('base','offbeat'):
            y=x.copy()
            if variant=='offbeat':
                u=np.arange(4800)/44100
                for sec in (t[1:]+t[:-1])/2:
                    i=round(sec*44100)
                    y[i:i+len(u)]+=.45*np.sin(2*np.pi*63*u)*np.exp(-26*u)
            yield '-'.join(map(str,(*design,variant))),y,t,t[::design[1]]

def probes():
    for label,x,*_ in examples():
        yield label,x
