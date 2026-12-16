"""Use a desktop terminal for Colab OAuth. No credentials enter this project."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import tempfile

NOTEBOOK=Path(__file__).resolve().parent/'notebooks/DPR-100-Beta5.2-GPU.ipynb'
DIGEST='4a20af34bd493a752f34ef53a831b307d73583363d8d7f96f8444334aaf3985e'

def script():
    raw=NOTEBOOK.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DIGEST:
        raise ValueError('Notebook changed. Review it and refresh the pinned digest.')
    code,=[''.join(c['source']) for c in json.loads(raw)['cells'] if c['cell_type']=='code']
    # The interactive CLI handles Drive authorization before remote execution.
    code=code.replace("drive.mount('/content/drive')","assert Path('/content/drive/MyDrive').is_dir()")
    compile(code,'beta52','exec')
    return code

def start(action,gpu,call):
    body=script()
    if action=='check':
        print('Beta 5.2 notebook hash and syntax verified. No GPU requested.')
        return
    call('sessions')
    if action=='link':
        return
    name='dpr52-'+secrets.token_hex(4)
    with tempfile.TemporaryDirectory() as path:
        worker=Path(path)/'gpu.py'
        worker.write_text(body,encoding='utf-8')
        print(f'Requesting {gpu} for {name}. Recovery command if interrupted: colab stop -s {name}',flush=True)
        call('new','-s',name,'--gpu',gpu)
        try:
            call('drivemount','-s',name)
            call('exec','-s',name,'--timeout','0','--file',str(worker))
        finally:
            call('stop','-s',name)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['check','link','run'])
    p.add_argument('--gpu',choices=['T4','L4','A100','H100','G4'],default='T4')
    args=p.parse_args()
    def call(*cmd):
        subprocess.run([os.environ.get('DPR_COLAB','colab'),*cmd],check=True)
    start(args.action,args.gpu,call)

if __name__=='__main__':main()
