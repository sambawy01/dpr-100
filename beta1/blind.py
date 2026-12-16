"""Generate private, randomized, full-length DAW listening packages."""
import json, os, secrets, shutil, subprocess, sys
from pathlib import Path
from random import SystemRandom
from alpha.report import write_csv
from alpha2.separate import verify


def design(ids):
    random=SystemRandom()
    cells=sorted({x.rsplit('__',1)[0] for x in ids})
    if len(cells)!=54 or sorted(ids)!=[f'{c}__t{i}' for c in cells for i in range(1,4)]:
        raise ValueError('incomplete design')
    for block in range(3):
        takes=[random.sample(range(1,4),3) for _ in cells]
        for seat in range(3):
            first=[f'{c}__t{t[seat]}' for c,t in zip(cells,takes)]
            random.shuffle(first)
            order=[(x,False) for x in first]
            for j,x in enumerate(random.sample(first[:30],6)):
                order.insert(random.randrange(42+j,55+j),(x,True))
            for i,(track,repeat) in enumerate(order):
                yield dict(panel=f'P{block*3+seat+1:02}',order=i+1,code=secrets.token_hex(10),
                           track=track,repeat=int(repeat))


def build(root,out):
    files={x['id']:x for x in json.loads(Path('pilot/v23-162.json').read_text())}
    out.mkdir(mode=0o700)
    key=list(design(files))
    write_csv(out/'PRIVATE.csv',key)
    cache={}
    for panel in sorted({x['panel'] for x in key}):
        folder=out/panel
        folder.mkdir()
        shutil.copy('beta1/instructions.md',folder)
        form=[]
        for row in key:
            if row['panel']!=panel:
                continue
            item=files[row['track']]
            path=folder/(row['code']+'.wav')
            sha=item['sha256']
            if sha in cache:
                os.link(cache[sha],path)
            else:
                src=root/'release/mixes'/item['file']
                verify(src,sha)
                subprocess.run(['ffmpeg','-nostdin','-v','error','-i',str(src),'-map','0:a:0',
                    '-map_metadata','-1','-bitexact','-ar','44100','-ac','2','-c:a','pcm_f32le',str(path)],check=True)
                path.chmod(0o400)
                cache[sha]=path
            form.append(dict(order=row['order'],code=row['code'],ready='',repair_seconds='',
                             unfinished='',recognized='',notes=''))
        write_csv(folder/'ratings.csv',form)
        print(panel,len(cache),flush=True)


if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
