import csv,collections,numpy as np
def rows(name):
 return list(csv.DictReader(open('beta3/results/'+name+'.csv')))
for r in rows('comparison'):
 print(r['model'],r['high'],r['accepted'],r['common'],' '.join(str(round(float(r[k]),3)) for k in ['core2','provisional','delta','provisional_rank','ref2','ref3','ref3_rank','high_only_fallback_rank','lower','upper']+(['matched_rank','matched_old_rank'] if 'matched_rank' in r else [])))
for name in ('tracks','references'):
 d=rows(name)
 for k in ['confidence','phase','pair']:
  print(name,k,collections.Counter(r[k] for r in d))
 for artist in set(r.get('artist','AI') for r in d):
  v=[r for r in d if r.get('artist','AI')==artist]
  print(artist,[(key,round(np.mean([float(r[key]) for r in v]),3)) for key in ['core2','provisional']],sum(r['confidence']=='abstain' for r in v))
for r in rows('contrasts'):
 if {r['a'],r['b']} in [{'heartmula_3b','elevenlabs_v25'},{'lyria_4','yue2_3b'},{'lyria_35','ace_xl'},{'lyria_4','heartmula_3b'}]:
  print(r['a'],r['b'],r['provisional'],r['provisional_lo'],r['provisional_hi'])
