import contextlib,gzip,io,json,tempfile,unittest
from pathlib import Path
from .build import source
from .state import State

class Mobile(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.root=Path(d.name)
        self.row=dict(kind='probe',label='a',large=[0.5],down=[],independent=[],independent_down=[])

    def test_integrity(self):
        def scan():return State(self.root,'fixture',[],['a','b'])
        s=scan()
        s.emit(self.row)
        self.assertEqual(scan().ok,{'a'})
        with self.assertRaises(ValueError):s.finish()
        file=s.cache/'a.json'
        file.write_text(file.read_text().replace('0.5','0.7'))
        self.assertFalse(scan().ok)
        file.write_text('{')
        self.assertFalse(scan().ok)

    def test_archive(self):
        ns={'__name__':'__main__'}
        exec(source(Path('..')).split("root=Path('/content/drive")[0],ns)
        ids=[k for _,k in ns['mixes']+ns['refs']]
        labels=ns['labels']
        self.assertEqual(len(ids),201)
        self.assertEqual(len(labels),96)
        self.assertEqual(next(ns['probes']())[0],labels[0])
        s=State(self.root,'fixture',ids,labels)
        with contextlib.redirect_stdout(io.StringIO()):
            s.emit(dict(kind='gpu',gpu='SIMULATION'))
            for k in labels:s.emit(dict(self.row,label=k))
            for k in ids:s.emit(dict(self.row,kind='record',sha=k,seconds=2,stem_rms=dict.fromkeys('abcdef',0),voiced_fraction=0,drums=[],pitch_step_p90=None,pitch_windows=[],novelty=[]))
            s.emit(dict(kind='done',count=201))
            State(self.root,'fixture',ids,labels).finish()
        self.assertEqual(len(gzip.decompress((self.root/'DPR52-events.jsonl.gz').read_bytes()).splitlines()),299)

    def launcher(self):
        (self.root/'drive/MyDrive').mkdir(parents=True)
        s=Path('beta52/launch.py').read_text().replace('from google.colab import drive','').replace("drive.mount('/content/drive')","").replace('/content',str(self.root)).replace('time.sleep(5)','time.sleep(.01)').replace('time.sleep(10*attempt)','time.sleep(.01)')
        ns={}
        exec(s,ns)
        return ns
    def test_retry(self):
        ns=self.launcher()
        ns['supervise']("""from pathlib import Path
import json
p=Path(__file__).parent/'first'
if not p.exists():
    p.touch()
    raise RuntimeError('simulated interruption')
Path(%r).write_text(json.dumps(dict(stage='VERIFIED',probes=96,recordings=201)))"""%str(ns['root']/'counts.json'))
        self.assertIn('simulated interruption',ns['journal'].read_text())
        self.assertIn('Attempt 2',ns['journal'].read_text())
        self.assertIn('COMPLETE',ns['status'].read_text())
    def test_no_gpu(self):
        ns=self.launcher()
        with self.assertRaises(RuntimeError):ns['supervise']('raise SystemExit(42)')
        self.assertIn('STOPPED',ns['status'].read_text())
