from alpha7.continuity import *
from alpha4.lab import fixture,SR as sr
from scipy.signal import resample_poly
for root in (352,400,440):
 a=fixture(root,'loop')[:sr*12]
 t=np.arange(len(a))/sr
 for k,y in [('loop',a),('gate',a*((t%.5)<.46)[:,None]),('trem',a*(.6+.4*np.sin(12*np.pi*t))[:,None]),('prog',fixture(root,'progression')[:len(a)])]:
  d=continuity(resample_poly(y.astype('f'),SR,sr,axis=0),[])
  print(root,k,len(d['events']),round(d['performance'],3),[x for x in d['events'] if x['units']>0][:1],flush=True)
