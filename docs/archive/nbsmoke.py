import json
nb=json.load(open('beta3/GPU_lab.ipynb'))['cells']
env={}
a=''.join(nb[2]['source']).replace('import torch, onnxruntime','import onnxruntime')
exec(a.split('assert torch')[0],env)
exec("models=Path('../models')\nHASHES="+a.split('HASHES=')[1].split('\n')[0],env)
b=''.join(nb[3]['source']).replace("neural=name=='beat_this_small0'","neural=False")
exec(b,env)
import os
os.chdir('../nbtest')
c=''.join(nb[4]['source']).split('profile=')[0].replace('in designs():','in [next(designs())]:')
exec(c,env)
print(env['rows'])
