import csv,collections,numpy as np
def rows(n):
 return list(csv.DictReader(open('beta2/results/'+n+'.csv')))
for r in rows('comparison'):
 print(r['model'],r['changed'],' '.join(str(round(float(r[k]),2)) for k in ('core1','core2','core2_rank','ref1','ref2','ref2_rank','half_rank')))
for k in ['tracks','references']:
 print(k,collections.Counter(r['decision'] for r in rows(k)))
 for a in {r.get('artist','AI') for r in rows(k)}:
  q=[r for r in rows(k) if r.get('artist','AI')==a]
  print(a,[(key,round(np.mean([float(r[key]) for r in q]),3)) for key in ['core1','core2','fixed','adaptive']])
for r in rows('tracks'):
 if r['decision']=='adaptive':print(r['track'],round(float(r['core2'])-float(r['core1']),2))
