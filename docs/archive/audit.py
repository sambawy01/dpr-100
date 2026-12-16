import build_leaderboard as b, numpy as np, itertools, scipy.stats as st, collections
from suite_prompts import GENRE_SUITE
r=b.load_and_validate()
m=[x['model_id'] for x in b.aggregate(r)[0]['models']]
print(collections.Counter((x.get('division'),x.get('duration_compliant')) for x in r))
print('max',max(x['dpr100_score'] for x in r),'sum error',max(abs(sum(x[f'p{i}_total'] for i in range(1,6))-x['dpr100_score']) for x in r))
print('target errors',sum((x['target_bpm'],x['target_key'])!=(g['bpm'],g['key']) for g in GENRE_SUITE for x in r if x['genre_id']==g['id']))
for k in ['dpr100_score','dpr100_key_agnostic']:
 a=np.array([[[x[k] for x in r if x['model_id']==m1 and x['genre_id']==g['id']] for g in GENRE_SUITE] for m1 in m])
 p=sorted((st.ttest_ind(a[i].flatten(),a[j].flatten(),equal_var=False).pvalue,i,j) for i,j in itertools.combinations(range(6),2))
 adj=0
 for z,(v,i,j) in enumerate(p):
  adj=max(adj,v*(15-z))
  if i==0 or adj<.05: print(m[i],m[j],round(v,5),round(adj,4))
 d=(a[0]-a[1]).mean(1)
 print(k,a.mean((1,2)),d,st.ttest_1samp(d,0).confidence_interval(),np.argmax(a.mean(2),axis=0))
for i in m:
 s=[x for x in r if x['model_id']==i]
 print(i,*[round(np.mean([x[k] for x in s]),2) for k in ['p1_total','p2_total','p3_total','p4_total','p5_total']],sum(x['dpr100_score']>=67 for x in s),sum(x['p3_ssm_pts']==12 for x in s),sum(x['true_peak_dbtp']>.1 for x in s))
