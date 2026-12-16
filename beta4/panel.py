"""Build separate participant packages. Never publish the key or recordings."""
import secrets,sys,zipfile,json,subprocess
from pathlib import Path
from collections import Counter
from alpha.report import write_csv
from alpha4.audit import read

def select(rows):
    rng=secrets.SystemRandom()
    forced=[x for x in rows if x['phase']=='shifted']
    models=sorted({x['model'] for x in rows})
    briefs=sorted({x['brief'] for x in rows})
    for _ in range(10000):
        slots=briefs*3
        seats=models*2
        for x in forced:
            slots.remove(x['brief'])
            seats.remove(x['model'])
        rng.shuffle(slots)
        cells=list(zip(seats,slots))
        if len(set(cells+[(x['model'],x['brief']) for x in forced]))!=18:
            continue
        picks=forced+[rng.choice([x for x in rows if (x['model'],x['brief'])==cell]) for cell in cells]
        if sum(x['source']=='unknown' for x in picks)>=3:
            return [x['track'] for x in picks]
    raise ValueError('no balanced panel')

def build(src,out):
    rng=secrets.SystemRandom()
    out.mkdir(mode=0o700)
    files={x['track']:src/x['panel']/(x['code']+'.wav') for x in read(src/'PRIVATE.csv')}
    ids=select(read(Path('beta4/results/tracks.csv')))
    key=[]
    for seat in ['Ali','Producer']:
        rng.shuffle(ids)
        order=ids.copy()
        for k,x in enumerate(rng.sample(ids[:7],3)):
            order.insert(rng.randrange(14+k,19+k),x)
        form=[]
        folder=out/seat
        folder.mkdir()
        for i,x in enumerate(order,1):
            code=secrets.token_hex(6)
            key.append(dict(seat=seat,order=i,code=code,track=x,repeat=int(x in order[:i-1])))
            form.append(dict(order=i,code=code,beat1_s='',beat2_s='',beat_conf='',bar1_s='',bar2_s='',
                beats_per_bar='',bar_conf='',ready='',repair_seconds='',unfinished='',recognized='',notes=''))
        write_csv(folder/'ratings.csv',form)
        (folder/'setup.txt').write_text('DAW and version\nMonitoring\nYears producing\n')
        (folder/'Start here.md').write_bytes(Path('beta4/session.md').read_bytes())
    write_csv(out/'PRIVATE.csv',key)
    for seat in ['Ali','Producer']:
        path=out/(seat+'.zip')
        with zipfile.ZipFile(path,'x') as z:
            for file in sorted((out/seat).iterdir()):
                z.write(file,file.name)
            for row in key:
                if row['seat']!=seat:
                    continue
                wav=files[row['track']]
                meta=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_entries',
                    'stream=codec_name,sample_rate,channels:format_tags:stream_tags','-of','json',str(wav)]))
                if meta['streams']!=[dict(codec_name='pcm_f32le',sample_rate='44100',channels=2)] or meta.get('format',{}).get('tags'):
                    raise ValueError('format or metadata')
                z.writestr(zipfile.ZipInfo(row['code']+'.wav'),wav.read_bytes())
        with zipfile.ZipFile(path) as z:
            assert z.testzip() is None and len(z.namelist())==24
            assert len(Counter(x.CRC for x in z.infolist() if x.filename.endswith('.wav')))==18
        print(seat,path.stat().st_size)

if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
