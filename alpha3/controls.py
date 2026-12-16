"""DPR-C 100-point adherence to six published briefs. No Core scores imported."""
import re
import math
import numpy as np
from suite_prompts import GENRE_SUITE
from dpr100 import parse_key_string

CAPS=dict(tempo=15,key=15,meter=5,chords=10,style=10,arrangement=15,
          duration=10,lyrics=10,vocal=5,production=5)
# Root and quality IDs use C major = 0, C minor = 1, C# major = 2, etc.
PLAN={
    'g1_deep_house':([11,2,21,1],'deephouse house electronic','drummachine|beat bass rhodes|electricpiano synthesizer|pad','female',-12),
    'g2_hiphop_rnb':([1,16,11,14],'hiphop rnb soul','drums|beat bass rhodes|electricpiano brass|horn','male',-12),
    'g3_afro_arabic':([5,20,15,18],'house world worldfusion','percussion|drums bass strings|violin','female',-12),
    'g4_acoustic_pop':([14,4,9,0],'pop popfolk singersongwriter','piano acousticguitar|guitar strings|violin bass','female',-13),
    'g5_indie_rock':([9,0,14,4],'indie rock alternativerock','drums bass electricguitar|guitar','male',-11),
    'g6_funk_neosoul':([20,15,1,10],'funk soul groove','bass drums guitar|electricguitar electricpiano|keyboard brass|horn','female',-12)}
# Extension intervals over the root for the 24 requested chord spellings.
EXT=[[(10,),(11,),(10,),(10,)],[(10,2),(11,),(10,),(10,)],
     [(),(),(10,),(10,)], [(),(),(10,),(11,)], [(),(),(),()],
     [(11,),(10,),(10,2),(10,)]]
REF={g['id']:g for g in GENRE_SUITE}


def words(s):
    return re.findall('[a-z0-9]+',s.lower().replace("'",'').replace('’',''))


def text_scores(lyrics,segments):
    # Undirected recognition. Align all words in sequence, including both choruses.
    sections=[words(s) for s in re.split(r'\[[^]]+\]',lyrics) if words(s)]
    ref=sum(sections,[])
    obs=words(' '.join(x['text'] for x in segments))
    # Longest common subsequence, normalized as an ordered token F1.
    prev=[0]*(len(obs)+1)
    for token in ref:
        row=[0]
        for j,other in enumerate(obs):
            row.append(prev[j]+1 if token==other else max(prev[j+1],row[-1]))
        prev=row
    f1=2*prev[-1]/(len(ref)+len(obs))
    # Distinct occurrences of ordered phrase cues. Skip unrecognized sections.
    positions={}
    for j in range(len(obs)-2):
        positions.setdefault(tuple(obs[j:j+3]),[]).append(j)
    best={-3:0}
    for section in sections:
        nxt=best.copy()
        for k in range(len(section)-2):
            for j in positions.get(tuple(section[k:k+3]),[]):
                nxt[j]=max(nxt.get(j,0),1+max(v for p,v in best.items() if p+3<=j))
        best=nxt
    return f1,max(best.values())/len(sections),len(obs)


def key_credit(got,requested):
    if got==requested:
        return 15
    root,minor=divmod(requested,2)
    other,mode=divmod(got,2)
    if (other+3*mode-root-3*minor)%12==0:
        return 8
    if mode==minor and (other-root)%12 in (5,7):
        return 4
    return 3 if root==other else 0


def chord_credit(observed,requested,extensions):
    def match(g,r,pitches,ext):
        quality=1 if g==r else .5 if g//2==r//2 else 0
        if not ext:
            return quality
        strength=np.mean([min(1,pitches[(r//2+v)%12]/.5) for v in ext])
        return quality*(.8+.2*strength)
    # One global cyclic rotation. Never reset for individual bars or transpose.
    return max(np.mean([match(x,requested[(i+k)%4],p,extensions[(i+k)%4])
                        for i,x,p in observed]) for k in range(4))


def within(x,free,half):
    return 1/(1+(max(0,abs(x)-free)/half)**2)


def tag_match(tags,group,half):
    # Reciprocal rank across the tag vocabulary. Supports equivalent label groups.
    score=max(tags[label] for label in group.split('|'))
    ahead=sum(v>score for v in tags.values())
    return 1/(1+ahead/half) if score>0 else 0.


def breakdown(tags):
    # Look for a late reduction and return of percussion, including half-time.
    x=np.asarray(tags['percussion'])
    values=[]
    for j in range(int(.5*len(x)),int(.84*len(x))):
        a,b,c=np.mean(x[j-4:j]),np.mean(x[j:j+3]),np.mean(x[j+3:j+7])
        values.append(np.clip((min(a,c)-b)/(.4*min(a,c)+.005),0,1))
    return float(max(values))


def evaluate(genre,raw,legacy,notes,tags,transcript):
    reference=REF[genre]
    chords,styles,instruments,voice,lufs=PLAN[genre]
    root,minor=parse_key_string(reference['key'])
    target=2*root+int(minor)
    clock=raw['clock']
    tempo_error=clock['bpm']/reference['bpm']-1
    text,order,n=text_scores(reference['lyrics'],transcript['segments'])
    genre_q=tag_match(tags['mtg_jamendo_genre'],styles.replace(' ','|'),5)
    instruments_q=np.mean([tag_match(tags['mtg_jamendo_instrument'],group,6)
                           for group in instruments.split()])
    # Four bars of bookends estimated from first and last sustained vocal activity.
    edges=[0 if notes[k] is None else within(notes[k]/notes['bar_sec']-4,1,2)
           for k in ['intro','outro']]
    dip=breakdown(tags)
    mono=raw['translation']['cancellation_db']
    tuning=within(notes['tuning'],5,20)
    delivery=[within(legacy['lufs']-lufs,1,3),within(raw['peak'],0,1) if raw['peak']>0 else 1]
    if 'mono' in reference['style'].lower():
        delivery.append(within(mono,.2,1))
    profile=tags['gender'][voice]
    values=dict(tempo=15*within(tempo_error,.005,.035),key=key_credit(notes['key'],target),
        meter=5*clock['bar_support'],chords=10*chord_credit(notes['bars'],chords,EXT[int(genre[1])-1]),
        style=5*(genre_q+instruments_q),arrangement=6*order+5*dip+2*sum(edges),
        duration=10*within(raw['duration']-reference['duration_sec'],3,15),lyrics=10*text,
        vocal=2*min(1,notes['vocal_fraction']/.35)+3*profile,
        production=tuning+4*np.mean(delivery))
    if not all(math.isfinite(v) and 0<=v<=CAPS[k]+1e-9 for k,v in values.items()):
        raise ValueError(values)
    diagnostics=dict(bpm_hit=int(abs(tempo_error)<=.015),key_hit=int(notes['key']==target),
        estimated_key=notes['key'],key_margin=notes['margin'],tempo_error_pct=tempo_error*100,
        genre_match=genre_q,instruments_match=instruments_q,ordered_cues=order,
        percussion_dip=dip,recognized_tokens=n,voice_match=profile,
        observed_bars=len(notes['bars']),seconds_error=raw['duration']-reference['duration_sec'])
    return values,diagnostics
