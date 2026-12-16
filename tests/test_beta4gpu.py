import contextlib,io,json,unittest,tempfile
from pathlib import Path
import numpy as np
from beta4gpu.worker import features,emit
from beta4gpu.compare import index,one,read
from beta4gpu.collect import collect
from beta4gpu.probes import examples

class TestGPU(unittest.TestCase):
    def test_transport(self):
        buf=io.StringIO()
        with contextlib.redirect_stdout(buf):
            emit(dict(kind='gpu',gpu='unit-test'))
            for i in range(201):
                emit(dict(kind='record',sha=str(i)))
            emit(dict(kind='done',count=201))
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'test'
            collect(buf.getvalue().splitlines(),p)
            events=list(map(json.loads,p.read_text().splitlines()))
            expected=set(map(str,range(201)))
            self.assertEqual(set(index(events,expected)),expected)
            with self.assertRaises(ValueError):
                index(events[:-1],expected)
            events[1]=events[2]
            with self.assertRaises(ValueError):
                index(events,expected)
    def test_frontend(self):
        label,x,t,b=next(examples())
        a=features(x[::2])
        self.assertEqual(a.shape[1],272)
        self.assertTrue(np.isfinite(a).all())
        self.assertTrue(np.all(a[:,136:]>=0))
    def test_disagree(self):
        t=np.arange(.25,40,.5)
        base=dict(seconds=40,flux=np.zeros(4000),dp=t,multi=t)
        base['flux'][(100*t).astype(int)]=5
        parts=dict(timing=20,harmony=15,structure=15,signal=15,mix=12,performance=10,editing=13)
        row=dict(sha='test',beta4=100,timing4=20)
        raw=dict(large=t,independent=t+.2,drums=t,down=t[::4],independent_down=[],stem_rms=dict.fromkeys('abcdef'),
            seconds=40,voiced_fraction=0,pitch_step_p90=None,novelty=[])
        def check():
            return one(row,raw,np.zeros(4000),np.zeros(4000),parts,base,dict(beats=t))
        self.assertEqual(check()['reason'],'disagreement')
        self.assertEqual(check()['delta'],0)
        raw['independent']=t
        self.assertEqual(check()['reason'],'accepted')
