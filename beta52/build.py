"""Generate a one-button Colab validation notebook with an embedded public manifest."""
import hashlib,json
from pathlib import Path
from beta4gpu.build import inputs
from beta3.stimuli import designs

def source(root):
    labels=['-'.join(map(str,(*d,v))) for d in designs() for v in ['base','offbeat']]
    manifest=inputs(root)
    ids=[k for _,k in manifest[1]+manifest[2]]
    assert len(set(ids))==201 and len(set(labels))==96
    body='\n'.join(Path(p).read_text() for p in ('beta52/state.py','beta52/worker.py','beta3/stimuli.py','beta4gpu/probes.py'))
    body+='\nassets,mixes,refs='+repr(manifest)+'\nlabels='+repr(labels)+'\n'
    tag=hashlib.sha256(body.encode()).hexdigest()[:16]
    body+="""
root=Path('/content/drive/MyDrive/DPR-100 Beta 5.2 GPU results')
state=State(root,'VERSION',[k for _,k in mixes+refs],labels)
saved=state.ok.__contains__
emit=state.emit
state.report('Checkpoint scan complete')
if state.ok!=set(state.expected) or not (state.cache/'done.json').exists():
    main(assets,mixes,refs,probes)
state.finish()
""".replace('VERSION',tag)
    compile(body,'worker','exec')
    return body

def build(root):
    body=source(root)
    assert "'''" not in body
    code=Path('beta52/launch.py').read_text()+"\nsupervise(r'''"+body+"''')\n"
    compile(code,'mobile','exec')
    intro="""# DPR-100 · Beta 5.2 GPU
**Tap the single ▶ below.** Approve Google Drive access when prompted. Use one GPU runtime at a time. Colab uses compute units.

**My Drive → DPR-100 Beta 5.2 GPU results** contains PROGRESS.txt, timestamped logs, verified checkpoints and DPR52-events.jsonl.gz after completion. Only measurements and diagnostics go to Drive. Model weights and audio stay on the temporary runtime.

Keep this tab open. If Colab ends your runtime, reopen the notebook and tap ▶ again. Verified work is reused. A stale timestamp means progress is unconfirmed.

This run measures 96 controls and 201 full recordings for subsequent comparison with Beta 5.1. No paid generation calls, listening keys or score changes."""
    cells=[dict(cell_type='markdown',source=intro.splitlines(True),metadata={'id':'intro52'}),
           dict(cell_type='code',source=code.splitlines(True),metadata={'id':'run52','cellView':'form'},outputs=[],execution_count=None)]
    meta=dict(accelerator='GPU',colab=dict(gpuType='T4',provenance=[]),kernelspec=dict(name='python3',display_name='Python 3'))
    path=root/'DPR-100-Beta5.2-GPU.ipynb'
    path.write_text(json.dumps(dict(nbformat=4,nbformat_minor=0,metadata=meta,cells=cells),ensure_ascii=False,indent=1))
    return path

if __name__=='__main__':print(build(Path('..')))
