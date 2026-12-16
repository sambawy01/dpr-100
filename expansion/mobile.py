from pathlib import Path
import json,hashlib
from .design import create
root=Path(__file__).parent
heart='4406d1edaddbc0e0adcc94c1206e49c355be6f75'
def build(name):
    briefs,jobs=create()
    jobs=[j for j in jobs if j['model']==name]
    ace=name=='ace_xl'
    title='ACE-Step XL Turbo' if ace else 'HeartMuLa 3B'
    packages=(['torch==2.9.1','diffusers==0.43.0','accelerate==1.16.0','transformers==5.27.1','soundfile==0.13.1']
        if ace else ['torch==2.6.0','torchaudio==2.6.0','torchvision==0.21.0','torchao==0.9.0','torchtune==0.4.0',
        'transformers==4.57.6','accelerate==1.12.0','vector-quantize-pytorch==1.27.15','einops==0.8.1',
        'soundfile==0.13.1','numpy==2.0.2','bitsandbytes==0.49.0'])
    code=(root/'render.py').read_text()
    ident=hashlib.sha256((code+repr(packages)+repr(jobs)).encode()).hexdigest()[:12]
    directory='DPR-100 Expansion 01/'+name+'-'+ident
    code+='\nname='+repr(name)+'\nbriefs='+repr(briefs)+'\njobs='+repr(jobs)+'''
root=Path(sys.argv[1])
try:
    run(root,name,briefs,jobs)
except Exception as e:
    atomic(root/'failure.json',dict(error=type(e).__name__,time=time.time()))
    raise
'''
    intro=f"""# DPR-100 • Generate 54 takes · {title}
**Runtime → Run all**. Select an L4 if available within your quota. The T4 fallback uses half precision and may exhaust memory. Only run one notebook at a time. Expect large dependency and checkpoint downloads. Allow about 4 GB of Drive space and 40 GB of temporary disk.

Approve Drive access to save the original WAVs, seeds, checksums and progress. Run all again after a disconnect to resume. All 18 briefs get one take before second and third passes. Retain every output, including failures and outliers. **These are new study recordings. They have no scores yet.**

Stop the GPU after completion using Runtime → Disconnect and delete runtime. Never send a login code or token to anyone."""
    setup=f'''#@title 1 · Connect and verify the GPU
import sys,subprocess,os,json,shutil
from pathlib import Path
from google.colab import drive
gpu=subprocess.check_output(['nvidia-smi','--query-gpu=name,memory.total,driver_version','--format=csv'],text=True)
print(gpu)
drive.mount('/content/drive')
out=Path('/content/drive/MyDrive')/{directory!r}
out.mkdir(exist_ok=True,parents=True)
(out/'runtime.txt').write_text(gpu)
print(out)
'''
    install=f'''#@title 2 · Install generation environment on the temporary Colab disk
subprocess.run([sys.executable,'-m','pip','install','-q','uv'],check=True)
venv=Path('/content/{name}-env')
if not (venv/'bin/python').exists():
    subprocess.run(['uv','venv','--python','3.11',str(venv)],check=True)
py=str(venv/'bin/python')
install=['uv','pip','install','--python',py]
subprocess.run(install+{packages!r},check=True)
'''
    if not ace:
        install+=f"""subprocess.run(install+['--no-deps','git+https://github.com/HeartMuLa/heartlib.git@{heart}'],check=True)
"""
    install+="""(out/'environment.txt').write_text(subprocess.check_output(['uv','pip','freeze','--python',py],text=True))
subprocess.run([py,'-c','import torch; assert torch.cuda.is_available(); print(torch.cuda.get_device_name())'],check=True)
"""
    launch="""#@title 3 · Generate full songs and verify each file
subprocess.run([py,'-u','/content/dpr_generate.py',str(out)],check=True)
print('Saved in',out)
"""
    cells=[]
    for i,body in enumerate([intro,setup,install,'%%writefile /content/dpr_generate.py\n'+code,launch]):
        c=dict(cell_type='code' if i else 'markdown',metadata={'id':'dprgen'+str(i)},source=body.splitlines(True))
        if i:
            compile(code if i==3 else body,'cell','exec')
            c.update(execution_count=None,outputs=[])
        cells.append(c)
    nb=dict(nbformat=4,nbformat_minor=0,metadata=dict(accelerator='GPU',colab=dict(gpuType='T4',provenance=[]),
        kernelspec=dict(name='python3',display_name='Python 3')),cells=cells)
    Path('../DPR-Generate-'+name+'.ipynb').write_text(json.dumps(nb,indent=1))
    print(directory)
if __name__=='__main__':
    for name in ['ace_xl','heartmula_3b']:build(name)
