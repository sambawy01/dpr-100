from alpha5.lab import *
a=fixture(400,'loop')
for f,rate in [(470,5),(540,5),(630,5),(505,4),(719,6.7)]:
 for depth in ([0,20,40] if rate==5 else [0,30,55]):
  b=render(a[:ORIGINAL*8],f,depth,rate)
  m=measure(resample_poly(b,SR,ORIGINAL,axis=0))
  print(f,depth,round(m['harmony'],2),len(m['band_ms']),flush=True)
for d in modulation():
 print(d['kind'],d['cents'],round(d['harmony'],2))
