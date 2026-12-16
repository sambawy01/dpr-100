"""Rebuild from the repository root. Unit IDs are stable across line edits."""
import ast, csv, hashlib, json
from pathlib import Path

purpose = {
'pilot':'Pin the 108 historical scorecards and implementation hashes|Exercise the 54-slot intake with malformed, missing and duplicate media|Measure whole-beat ambiguity after silence|Compare an audible return with its expected clock',
'alpha':'Recover known phase jumps across eight silent bars|Protect repeating phrases and static material|Recover the imposed tuning offset|Check pillar totals, midpoint, ties and paired resampling',
'alpha2':'Separate breaks, skipped beats and groove from persistent slips|Keep arrangement and aesthetic choices outside the technical penalty|Distinguish continuous tonal evidence from dissonance and tuning choices|Expose gaps in source evidence|Test stereo losses on folding to mono|Exercise transient and silent edge cases|Distinguish recurring damage from a quiet break|Challenge a falsely confident neural grid',
'alpha3':'Verify peak trim, DC removal and endpoint fades without mutating the input|Leave a clean source untouched|Keep gain corrections linear|Audit stereo repair behavior|Check the cost assigned to corrective operations|Test brief adherence independently of Core|Exercise the lyric comparison|Check an exact match to the requested controls',
'alpha3_panel':'Reconcile all identities and score evidence|Rebuild model summaries from individual scores|Evaluate controls under alternative briefs',
'alpha4':'Verify the common 94-point comparison budget|Remove only source-dependent controls|Exercise missing evidence handling|Keep the direct pipeline free of learned source masks|Check response to increasing defect severity|Account for all intended neutrality comparisons',
'alpha4_panel':'Reproduce the predecessor panel and hashes|Check the matched comparison across all briefs|Confirm aggregate ordering',
'alpha5':'Handle insufficient evidence|Separate smooth vibrato from irregular jitter|Localize known interruptions|Preserve results when channels are exchanged',
'alpha5_panel':'Match the release inventory|Recalculate model ranks|Reconstruct score evidence',
'alpha6':'Check aggregation and bounds|Test graduated penalties|Challenge rhythmic dips|Verify event accounting|Reject invalid inputs',
'alpha6_panel':'Test interleaved recurrences|Rebuild aggregate evidence|Confirm rank order|Reconcile recorded stress experiments',
'alpha7':'Protect pitch evidence under amplitude modulation|Compare smooth motion to increasing pitch jitter|Retain periodic damage on changing material|Exempt a repeated identical phrase|Localize damage on one channel|Reject invalid signals|Protect recurring smooth fades',
'alpha7_panel':'Lock the previous version and identities|Verify the ordering|Recalculate lab equations|Check the full challenge matrix|Check deep modulation and periodic fault behavior',
'beta1':'Verify the producer study design|Exercise blind scoring on simulated responses|Check artist weighting and bootstrap consistency|Reconcile the archived calibration outputs',
'beta2':'Verify frozen inputs|Probe time series with ramps and clock changes|Reconcile 201 stored observations and paired contrasts|Verify synthetic and injected timing stresses',
'beta3':'Require one-to-one beat matching|Evaluate consensus with a missing engine|Withhold timing under inadequate support|Validate the predecessor manifest|Rebuild aggregate statistics|Audit ensemble lab outputs|Expose phase ambiguity',
'beta4':'Preserve bar numbering across missing events|Avoid inferring bar starts from silence|Check competing meter rotations|Reconcile the frozen proposal counts',
'beta4gpu':'Reject incomplete or duplicated simulated transmissions|Check BeatNet feature dimensions and numerical validity|Preserve score fallback on neural disagreement',
'expansion':'Validate prompts, seeds and balance of planned slots|Check resumable generation bookkeeping',
'lab':'Test intentional recurring rests versus isolated silence|Match rhythmic controls while varying harmony|Require correct time and channel|Preserve missing pitch estimates|Check TEMPU export and reject a corrupted note',
'engine':'Preserve pickup offset|Reject a loop crossing a beat gap|Keep ambiguous meter unknown|Render a triple-meter loop|Reject changed transport or media|Detect differences in external dry returns|Preserve terminal samples across audio buffer boundaries',
'grid':'Handle empty timelines|Require musical and acoustic evidence for beat zero|Select long, short or variable timing|Recover half-time pulse|Resolve double-time evidence|Reject unsupported bar assignments',
'mobile':'Invalidate modified and truncated checkpoints|Reassemble a simulated 299-row archive|Recover from a simulated process failure|Stop on missing CUDA without spending all retries',
}
def build():
    paths=sorted(p for p in Path('.').glob('*/test_*.py') if p.parent.name in {'tests','beta5','beta51','beta52','groundtruth'})
    count=0
    text=['# DPR-100 automated test register','',
          'Each linked test includes the input construction and exact checks. Assertion extracts below use Python syntax. Follow the source link for loops, branches, tolerances and exception paths. Test methods, synthetic variants and independent recordings are different units. See [experiment history](EXPERIMENTS.md) and [data inventory](EVIDENCE.md).','']
    for p in paths:
        mod=p.stem[5:]
        lines=p.read_text()
        tests=[(c.name,f) for c in ast.parse(lines).body if isinstance(c,ast.ClassDef) for f in c.body if isinstance(f,ast.FunctionDef) and f.name.startswith('test_')]
        text.extend([f'## {p} · {len(tests)} checks',''])
        for (c,f),why in zip(tests,purpose[mod].split('|'),strict=True):
            count+=1
            code=[ast.unparse(n) for n in ast.walk(f) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr.startswith('assert')]
            text.extend([f'### [{c}.{f.name}](../{p}#L{f.lineno}-L{f.end_lineno})','',why+'.','',f'Run with `python -m unittest {p.parent.name+"." if p.parent.name!="tests" else ""}{p.stem}.{c}.{f.name}`',''])
            if code:text.extend(['<details><summary>Checks</summary>','','```python',*code,'```','','</details>',''])
    text.insert(2,f'{count} methods in {len(paths)} modules. Run from the DPR root with the test directory and root on PYTHONPATH, plus Voxa for the engine tests. See [desktop setup](../DESKTOP.md).\n')
    Path('docs/TESTS.md').write_text('\n'.join(text))
    out=['# Evidence inventory','','Entries count CSV data rows or top-level JSON items. Rows can describe repeated conditions, controls or aggregates. They do not count independent songs. Use the headers to trace each measurement.','','| Data | Entries | Fields or shape |','|---|---:|---|']
    hashes=[]
    for p in sorted(Path('.').glob('*/results/*')):
        if p.suffix=='.csv':
            with p.open() as f:
                r=csv.reader(f)
                fields=', '.join(next(r))
                n=sum(1 for _ in r)
        elif p.suffix=='.json':
            d=json.loads(p.read_text())
            n=len(d)
            fields='JSON object' if isinstance(d,dict) else 'JSON array'
        else:continue
        hashes.append(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p))
        out.append(f'| [{p}](../{p}) | {n} | {fields} |')
    Path('docs/EVIDENCE.md').write_text('\n'.join(out)+'\n')
    Path('docs/evidence.sha256').write_text('\n'.join(hashes)+'\n')
    print(count,len(hashes))

if __name__=='__main__':build()
