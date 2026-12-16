from collections import Counter
from pathlib import Path
import tempfile,unittest,json,csv
from expansion.design import create,key,root
class Expansion(unittest.TestCase):
    def test_design(self):
        briefs,jobs=create()
        self.assertEqual(json.loads((root/'prompts.json').read_text()),briefs)
        with (root/'queue.csv').open() as f:
            self.assertEqual(list(csv.DictReader(f)),[{k:str(v) for k,v in j.items()} for j in jobs])
        self.assertEqual(len({b['lyrics'] for b in briefs}),18)
        self.assertEqual(len(set(j['seed'] for j in jobs)),486)
        with open('beta4/results/tracks.csv') as f:
            old=list(csv.DictReader(f))
        self.assertFalse({j['id'] for j in jobs}&{r['track'] for r in old})
        totals=Counter((r['model'],r['brief']) for r in old)
        lookup={b['id']:b for b in briefs}
        for j in jobs:
            b=lookup[j['brief']]
            self.assertEqual(key(b),j['prompt_sha256'])
            totals[j['model'],b['genre']]+=1
        self.assertEqual(len(totals),108)
        self.assertEqual(set(totals.values()),{6})
    def test_checkpoint(self):
        try:
            from expansion.render import restore,atomic,check,sf,np
        except ModuleNotFoundError as e:
            if e.name=='soundfile': self.skipTest('soundfile optional')
            raise
        with tempfile.TemporaryDirectory() as d:
            j=create()[1][0]
            f=Path(d)/(j['id']+'.wav')
            self.assertIsNone(restore(f.parent,j))
            sf.write(f,np.zeros((1024,2)),48000)
            r=dict(job=j,**check(f))
            self.assertEqual(r['flags'],['duration','invalid_audio'])
            with self.assertRaises(ValueError):restore(f.parent,j)
            atomic(f.with_suffix('.json'),r)
            self.assertEqual(restore(f.parent,j),r)
            f.write_bytes(b'corrupt')
            with self.assertRaises(ValueError):restore(f.parent,j)
