import numpy as np,json
from pathlib import Path
from alpha.rhythm import timing
for d in json.loads(Path('beta1/catalog.json').read_text()):
 f=Path('../refbeats')/(d['sha256']+'.npz')
 if not f.exists():
  print('missing',d['title'])
  continue
 try:
  with np.load(f) as z:
   b=timing(z['logits'],z['mel'].astype('f'))
   if len(b['downbeat_times'])<10:print('sparse',d['title'],len(b['downbeat_times']))
 except Exception as e: print('fail',d['title'],e)
