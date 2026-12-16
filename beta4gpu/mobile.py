"""Generate the mobile Colab notebook from the same public inputs and GPU worker."""
from pathlib import Path
import json,hashlib
from .build import inputs

setup="""#@title Start or resume • check GPU and connect Google Drive
from pathlib import Path
from google.colab import drive
import subprocess, sys
subprocess.run(['nvidia-smi','--query-gpu=name,memory.total','--format=csv'],check=True)
drive.mount('/content/drive')
out = Path('/content/drive/MyDrive/DPR-100 Beta 4 GPU results')
out.mkdir(exist_ok=True)
print('Saving progress in',out.name)
"""
checkpoint="""
root=Path('/content/drive/MyDrive/DPR-100 Beta 4 GPU results')
cache=root/'checkpoints-ID'
cache.mkdir(exist_ok=True)
def saved(name):
    path=cache/(name+'.json')
    if not path.exists():
        return False
    try:
        r=json.loads(path.read_text())
        return r.get('sha',r.get('label'))==name and r['kind'] in ['record','probe']
    except (KeyError,ValueError):
        return False

def emit(row):
    name=row.get('sha',row.get('label',row['kind']))
    tmp=cache/(name+'.tmp')
    tmp.write_text(json.dumps(row,allow_nan=False))
    tmp.replace(cache/(name+'.json'))
    if row['kind']=='probe' and row['label'].endswith('offbeat'):
        print('Probe pair',row['label'][:-8],flush=True)
"""
finish="""
ids=[s for _,s in mixes+refs]
labels=[label for label,x in probes()]
assert len(set(ids))==201 and len(set(labels))==96
assert all(saved(k) for k in labels+ids)
import gzip
tmp=root/'DPR4-events.jsonl.gz.part'
with gzip.open(tmp,'wt') as f:
    for k in ['gpu']+labels+ids+['done']:
        f.write((cache/(k+'.json')).read_text()+'\\n')
tmp.replace(root/'DPR4-events.jsonl.gz')
print('COMPLETE • 201 recordings and 96 probes saved to My Drive • DPR4-events.jsonl.gz',flush=True)
"""
def build(root):
    worker=Path('beta4gpu/worker.py').read_text()
    worker=worker[:worker.index('def emit')]+worker[worker.index('def fetch'):]
    worker=worker.replace('if not file.exists():','if not file.exists() or hashlib.sha256(file.read_bytes()).hexdigest()!=digest:')
    worker=worker.replace('        archive=folder',"""        if all(saved(s) for key,s in mixes if key.startswith(url.split('/')[-1][:-4]+'/')):
            continue
        archive=folder""")
    worker=worker.replace('    for url,sha in refs:','    for url,sha in refs:\n        if saved(sha): continue')
    worker=worker.replace('    seen=set()', '    seen={s for _,s in mixes+refs if saved(s)}')
    worker=worker.replace('        if sha in seen:', '        if saved(sha): continue\n        if sha in seen:')
    worker=worker.replace('        emit(dict(kind=\'probe\'', '        if saved(label): continue\n        emit(dict(kind=\'probe\'')
    worker=worker.replace('        if all(saved(s) for key,s in mixes if key.startswith(url.split(\'/\')[-1][:-4]+\'/\')):',"""        group=[s for key,s in mixes if key.startswith(url.split('/')[-1][:-4]+'/')]
        if group and all(saved(s) for s in group):""")
    source=worker+'\n'+Path('beta3/stimuli.py').read_text()+'\n'+Path('beta4gpu/probes.py').read_text()
    source+='\nassets,mixes,refs='+repr(inputs(root))+'\n'
    source+=checkpoint.replace('checkpoints-ID','checkpoints-'+hashlib.sha256(source.encode()).hexdigest()[:12])
    source+='\nmain(assets,mixes,refs,probes)\n'+finish
    compile(source,'worker','exec')
    intro="""# DPR-100 · Beta 4 GPU
**Choose Runtime → Run all.** If prompted for hardware, select T4 GPU. Review the code and Google Drive permission before running. No terminal or CLI code is required.

The job uses your Colab quota. It downloads public audio and pretrained models to temporary storage, then processes 96 audio probes and 201 full recordings. The notebook requests access to your mounted Drive. It writes measurements and checkpoints in **My Drive → DPR-100 Beta 4 GPU results**. No recordings are copied to Drive.

Keep Colab open. If interrupted, use **Run all** again. Completed records are skipped. When **COMPLETE** appears, return to the chat for the ranking comparison against the frozen local baseline."""
    cells=[]
    for typ,body in [('markdown',intro),('code',setup),('code','#@title Run validation • automatic checkpoints\n%%writefile /content/dpr4_worker.py\n'+source),('code',"""#@title Process recordings and save the result
subprocess.run([sys.executable,'-u','/content/dpr4_worker.py'],check=True)
""")]:
        body=body.replace('#@title Run validation • automatic checkpoints\n%%writefile','%%writefile')
        c=dict(cell_type=typ,metadata={'id':'dpr4cell'+str(len(cells))},source=body.splitlines(True))
        if typ=='code':
            c.update(execution_count=None,outputs=[])
        cells.append(c)
    nb=dict(nbformat=4,nbformat_minor=0,metadata=dict(accelerator='GPU',colab=dict(gpuType='T4',provenance=[]),
        kernelspec=dict(name='python3',display_name='Python 3')),cells=cells)
    (root/'DPR-100-Beta4-GPU.ipynb').write_text(json.dumps(nb,ensure_ascii=False,indent=1))
if __name__=='__main__':
    build(Path('..'))
