"""Inventory untouched pilot audio. Never trim, normalize or submit recordings."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess

from suite_prompts import GENRE_SUITE

ROOT = Path(__file__).resolve().parents[1]
GENRES = {g['id']: g for g in GENRE_SUITE}
AUDIO = {'.flac', '.wav', '.mp3', '.m4a', '.aiff', '.ogg', '.opus', '.aac', '.aif'}


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def slots(models):
    for model in models:
        for genre in GENRES:
            for take in range(1, 4):
                yield f'{genre}__{model}__t{take}', model, genre, take


def probe(path):
    result = subprocess.run([
        'ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries',
        'stream=codec_name,sample_rate,channels,bits_per_raw_sample,bits_per_sample,duration:format=duration',
        '-of', 'json', str(path.resolve())], capture_output=True, check=True, text=True)
    info = json.loads(result.stdout)
    if len(info['streams']) != 1:
        raise ValueError('expected one audio stream')
    audio = info['streams'][0]
    seconds = float(audio.pop('duration', None) or info['format']['duration'])
    if not math.isfinite(seconds) or seconds <= 0:
        raise ValueError('invalid duration')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-i',
                    str(path.resolve()), '-map', '0:a:0', '-f', 'null', '-'],
                   check=True, capture_output=True)
    return dict(audio, duration_sec=seconds, sha256=digest(path))


def inventory(directory, models):
    rows = {}
    for key, model, genre, take in slots(models):
        rows[key] = dict(id=key, model_id=model, genre_id=genre, take=take,
                         target_bpm=GENRES[genre]['bpm'], target_key=GENRES[genre]['key'],
                         target_duration_sec=GENRES[genre]['duration_sec'], status='missing')
    issues, seen = [], {}
    for path in sorted(directory.iterdir()):
        if path.name.startswith('.'):
            continue
        row = rows.get(path.stem)
        if not path.is_file() or path.suffix.lower() not in AUDIO or row is None:
            issues.append(f'unexpected entry {path.name}')
            continue
        if row['status'] != 'missing':
            issues.append(f'multiple files for {path.stem}')
            continue
        row.update(file=path.name, status='invalid')
        try:
            data = probe(path)
        except (subprocess.CalledProcessError, ValueError, KeyError) as exc:
            issues.append(f'{path.name}: {exc}')
            continue
        row.update(data, status='decoded')
        previous = seen.setdefault(data['sha256'], path.name)
        if previous != path.name:
            issues.append(f'identical bytes: {previous} and {path.name}')
        if data['duration_sec'] < 110:
            issues.append(f'legacy short clip, retained for review: {path.name}')
    return list(rows.values()), issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('models', nargs=3)
    args = parser.parse_args()
    if len(set(args.models)) != 3 or not all(re.fullmatch('[a-z0-9]+(_[a-z0-9]+)*', m) for m in args.models):
        parser.error('supply three distinct lowercase model IDs with optional underscores')
    if not args.directory.is_dir():
        parser.error('audio directory does not exist')
    rows, issues = inventory(args.directory, args.models)
    count = sum(r['status'] == 'decoded' for r in rows)
    print(json.dumps(dict(decoded=count, expected=len(rows), issues=issues, tracks=rows),
                     indent=2, allow_nan=False))
    return int(count != len(rows) or bool(issues))


if __name__ == '__main__':
    raise SystemExit(main())
