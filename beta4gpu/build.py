"""Bundle the public release inventory and probe generator without private recordings."""
from pathlib import Path
import json,sys

def inputs(root):
    assets=[(r['browser_download_url'],r['digest'].split(':')[1])
            for r in json.loads((root/'release/release.json').read_text())['assets']
            if r['name'].endswith('.zip') and not r['name'].startswith('00')]
    mixes=[(r['source'],r['sha256']) for r in json.loads(Path('pilot/v23-162.json').read_text())]
    refs=[(r['url'],r['sha256']) for r in json.loads(Path('beta1/catalog.json').read_text())]
    assert (len(assets),len(mixes),len(refs))==(9,162,39)
    return assets,mixes,refs

def build(root):
    text='\n'.join(Path(p).read_text() for p in ('beta4gpu/worker.py','beta3/stimuli.py','beta4gpu/probes.py'))
    text+='\nmain(*'+repr(inputs(root))+',probes)\n'
    compile(text,'worker','exec')
    (root/'colab-state/run.py').write_text(text)

if __name__=='__main__':
    build(Path(sys.argv[1]))
