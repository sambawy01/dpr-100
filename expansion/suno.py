"""Offline bridge for Forge. The queue is immutable and contains no recordings."""
import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent


def plan():
    briefs = {b['id']: b for b in json.loads((ROOT / 'prompts.json').read_text())}
    groups = {}
    with (ROOT / 'queue.csv').open() as f:
        for job in csv.DictReader(f):
            if job['model'] != 'suno_61':
                continue
            brief = briefs[job['brief']]
            digest = hashlib.sha256(json.dumps(brief, sort_keys=True).encode()).hexdigest()
            if digest != job['prompt_sha256']:
                raise ValueError('Prompt drift')
            group = groups.setdefault(brief['id'], [])
            job['seed'], job['take'] = int(job['seed']), int(job['take'])
            group.append(job)
    if len(groups) != 18:
        raise ValueError('Unexpected panel')
    for key, jobs in groups.items():
        if [j['take'] for j in jobs] != [1, 2, 3]:
            raise ValueError('Unexpected take order')
        b = briefs[key]
        for i in (0, 2):
            yield dict(id=f'{key}-pair-{1+i//2}', jobs=jobs[i:i+2],
                       args=dict(title=b['title'], style=b['style'], lyrics=b['lyrics'], model='v6.1'))


def verify(folder):
    import numpy as np
    import soundfile as sf
    seen, clips, groups, report = set(), set(), {}, []
    for pair in plan():
        for index, job in enumerate(pair['jobs']):
            p = folder / job['id']
            if not p.with_suffix('.json').exists() or not p.with_suffix('.wav').exists():
                report.append((job['id'], 'missing'))
                continue
            r = json.loads(p.with_suffix('.json').read_text())
            ids = r['clip_ids']
            if (r['job'] != job or r['request'] != pair['args'] or r['pair'] != pair['id']
                    or r['provider'] != 'suno' or r['seed_sent'] is not False
                    or r['native_multitrack'] is not False or len(set(ids)) != 2
                    or r['clip_id'] != ids[index] or r['clip_id'] in clips
                    or groups.setdefault(pair['id'], ids) != ids):
                raise ValueError(f'Provenance mismatch {p.name}')
            clips.add(r['clip_id'])
            wav = p.with_suffix('.wav')
            digest = hashlib.sha256(wav.read_bytes()).hexdigest()
            if digest != r['sha256']:
                raise ValueError(f'Hash mismatch {p.name}')
            x, sr = sf.read(wav, always_2d=True, dtype='float32')
            flags = []
            if not len(x) or not np.isfinite(x).all() or np.max(abs(x)) < 1e-6:
                flags.append('invalid_audio')
            if r.get('reported_model') != 'v6.1':
                flags.append('model_unverified')
            if digest in seen:
                flags.append('duplicate')
            if x.shape[1] != 2:
                flags.append('channels')
            if not 145 <= len(x)/sr <= 155:
                flags.append('duration')
            seen.add(digest)
            report.append((p.name, ','.join(flags) or 'ok'))
    return report


if __name__ == '__main__':
    if len(sys.argv) == 1:
        print(json.dumps(list(plan()), ensure_ascii=False, indent=2))
    else:
        report = verify(Path(sys.argv[1]))
        print(json.dumps(report, indent=2))
        sys.exit(int(any(status != 'ok' for _, status in report)))
