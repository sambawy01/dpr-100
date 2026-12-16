from beta3.lab import *
from alpha4.audit import read
out=Path('beta3/results')
rows=read(out/'lab.csv')
for i,r in enumerate(rows):
 if r['case']=='jitter55':
  rows[i]=job((Path('..'),'jitter55-'+r['texture']+'.wav'))
write_csv(out/'lab.csv',rows)
(out/'lab_events.json').write_text(json.dumps({r['sha']:json.loads((Path('../b3lab')/(r['sha']+'.json')).read_text()) for r in rows},allow_nan=False,sort_keys=True))
from beta3.diagnostics import summarize
summarize(out)
