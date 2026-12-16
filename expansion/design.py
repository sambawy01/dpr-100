import csv,hashlib,json,random
from pathlib import Path
from suite_prompts import GENRE_SUITE
root=Path(__file__).parent
def key(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def create():
    with open('beta4/results/tracks.csv') as f:
        old=list(csv.DictReader(f))
    models=sorted({r['model'] for r in old})
    counts={x['id']:1 for x in GENRE_SUITE}
    briefs=[]
    for line in (root/'briefs.txt').read_text().splitlines():
        g,genre,title,bpm,tonic,chords,desc,v,h,w=line.split('|')
        counts[g]=counts.get(g,0)+1
        style=f'{genre}, constant {bpm} BPM, 4/4, {tonic}, A440, {chords}. {desc} Full 150 second vocal song. Four bar intro, verse, chorus, second verse, chorus, drumless breakdown, final chorus on the original grid and clean outro. No clipping.'
        lyrics=f'[Intro]\n\n[Verse 1]\n{v}\n\n[Chorus]\n{h}\n\n[Verse 2]\n{w}\n\n[Chorus]\n{h}\n\n[Breakdown]\n{" / ".join(h.split(" / ")[:2])}\n\n[Chorus]\n{h}\n\n[Outro]'.replace(' / ','\n')
        briefs.append(dict(id=f'{g}_b{counts[g]}',genre=g,title=title,bpm=int(bpm),key=tonic,style=style,lyrics=lyrics,duration_sec=150))
    assert len(counts)==12 and set(counts.values())=={2}
    jobs=[]
    for m in models:
        for t in range(1,4):
            run=briefs.copy()
            random.Random(3400+t).shuffle(run)
            for b in run:
                name=f"{b['id']}__{m}__t{t}"
                jobs.append(dict(id=name,model=m,brief=b['id'],take=t,seed=int(key(name)[:8],16)%2147483647,prompt_sha256=key(b)))
    assert len({j['seed'] for j in jobs})==len({j['id'] for j in jobs})==486
    return briefs,jobs
if __name__=='__main__':
    briefs,jobs=create()
    (root/'prompts.json').write_text(json.dumps(briefs,indent=2))
    with (root/'queue.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=jobs[0],lineterminator='\n')
        w.writeheader()
        w.writerows(jobs)
