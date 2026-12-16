import numpy as np,json,csv
from beta3.ensemble import f1
e=json.load(open('beta3/results/lab_events.json'))
for r in list(csv.DictReader(open('beta3/results/lab.csv')))[:29:2]:
 a=e[r['sha']]
 t=np.array(a['consensus'])
 m=(t[:-1]+t[1:])/2
 p=np.load('../b4raw/'+r['sha']+'.npy')[0]
 def rise(t):
  i=np.rint(t*100).astype(int)
  v=lambda k: p[np.clip(i[:,None]+np.arange(k,k+6),0,len(p)-1)].mean(1)+np.percentile(p,95)*.01
  return np.percentile(10*np.log10(v(1)/v(-7)),[25,50,75]).round(1)
 print(r['case'],rise(t),rise(m),round(f1(m,a['multi'],.07),2),r['multi_f1'])
