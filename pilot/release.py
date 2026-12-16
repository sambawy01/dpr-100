"""Verify local copies of the v2.3-162songs release against its GitHub metadata."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import re
import shutil
import sys
import zipfile

from .intake import digest, probe, slots, GENRES

MODELS = ('elevenlabs_v25', 'ace_xl', 'lyria_4', 'suno_61', 'yue2_3b',
          'diffrhythm_2', 'minimax_music3', 'lyria_35', 'heartmula_3b')


def verify_archive(folder, asset):
    path = folder / asset['name']
    if path.stat().st_size != asset['size'] or 'sha256:' + digest(path) != asset['digest']:
        raise ValueError(f'Archive mismatch: {path}')
    return zipfile.ZipFile(path)


def collect(folder, asset, model, cards, mixes):
    results = []
    with verify_archive(folder, asset) as archive:
        for item in archive.infolist():
            if item.is_dir():
                continue
            name = Path(item.filename)
            match = re.fullmatch(r'G([1-6])_.*__Take([123])__DPR-([0-9.]+)', name.stem)
            if not match or name.suffix.lower() not in ('.wav','.mp3','.flac','.m4a','.ogg'):
                raise ValueError(item.filename)
            g, take, score = match.groups()
            key = f'{list(GENRES)[int(g)-1]}__{model}__t{take}'
            card = cards[key]
            if abs(float(score)-card['dpr100_score']) > .051:
                raise ValueError(item.filename)
            path = mixes / (key + name.suffix.lower())
            with archive.open(item) as src, path.open('wb') as dest:
                shutil.copyfileobj(src, dest)
            row = dict(id=key, source=item.filename, file=path.name, **probe(path))
            row['legacy_duration'] = card.get('actual_duration_sec')
            row['legacy_score'] = card['dpr100_score']
            results.append(row)
    if len({r['id'] for r in results}) != 18 or len(results) != 18:
        raise ValueError(model)
    print(model, len(results), flush=True)
    return results


def main(folder):
    metadata = json.loads((folder/'release.json').read_text())
    assets = sorted(metadata['assets'], key=lambda x:x['name'])
    if metadata['tag_name'] != 'v2.3-162songs' or len(assets)!=10:
        raise ValueError('Unexpected release')
    mixes = folder/'mixes'
    mixes.mkdir(exist_ok=True)
    with verify_archive(folder, assets[0]) as archive:
        cards = {key: json.loads(archive.read(f'00_Test_Data/scorecards/{key}.json'))
                 for key, *_ in slots(MODELS)}
    for key, model, genre, take in slots(MODELS):
        c = cards[key]
        if (model,genre,take,GENRES[genre]['bpm'],GENRES[genre]['key']) != (
                c['model_id'],c['genre_id'],c['take'],c['target_bpm'],c['target_key']):
            raise ValueError(key)
    with ThreadPoolExecutor(4) as pool:
        jobs = [pool.submit(collect,folder,a,m,cards,mixes) for a,m in zip(assets[1:],MODELS)]
        rows = [r for job in jobs for r in job.result()]
    (folder/'inventory.json').write_text(json.dumps(rows, indent=2)+'\n')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
