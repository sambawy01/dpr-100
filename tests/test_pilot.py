import json
from pathlib import Path
import shutil
import tempfile
import unittest
import wave

import numpy as np
from pilot.intake import ROOT, digest, inventory, slots
from pilot.timing import return_error_ms


class Pilot(unittest.TestCase):
    def test_baseline(self):
        manifest = json.loads((ROOT/'pilot/v23.json').read_text())['sha256']
        self.assertEqual(sum(k.startswith('scorecards/') for k in manifest), 108)
        for path, expected in manifest.items():
            self.assertEqual(digest(ROOT/path), expected, path)

    def test_inventory(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            models = ['one', 'two', 'three']
            paths = [folder/(key+'.wav') for key, *_ in slots(models)]
            self.assertEqual(len(set(paths)), 54)
            for i, path in enumerate(paths):
                with wave.open(str(path), 'wb') as audio:
                    audio.setparams((1, 2, 8000, 0, 'NONE', ''))
                    audio.writeframes(bytes([i, 0]) * (8000*111))
            rows, issues = inventory(folder, models)
            self.assertFalse(issues)
            self.assertEqual(sum(r['status']=='decoded' for r in rows), 54)
            shutil.copyfile(paths[0], paths[1])
            paths[2].write_bytes(b'broken')
            paths[3].rename(folder/'wrong.wav')
            with wave.open(str(paths[4]), 'wb') as audio:
                audio.setparams((1, 2, 8000, 0, 'NONE', ''))
                audio.writeframes(bytes(16000))
            rows, issues = inventory(folder, models)
            self.assertEqual(len(issues), 4)
            self.assertEqual(rows[2]['status'], 'invalid')
            self.assertEqual(rows[3]['status'], 'missing')
            self.assertEqual(rows[4]['duration_sec'], 1)
            self.assertEqual(rows[0]['sha256'], rows[1]['sha256'])

    def test_whole_beat(self):
        k = np.r_[0:160,192:300]
        for shift in [-.12, 0, .12, .25, .50]:
            self.assertAlmostEqual(return_error_ms(k*.5 + .07 + (k>=192)*shift, k, 120, 192), shift*1000)
        with self.assertRaises(ValueError):
            return_error_ms(k*.5, k, 120, 180)

    def test_audio_return(self):
        from dpr100 import evaluate_pillar1_temporal
        sr = 44100
        t = np.arange(round(.08*sr))/sr
        kick = np.sin(2*np.pi*(90*t-160*t*t))*np.exp(-50*t)
        indices = np.r_[0:160,192:300]
        for delay in (0, .12, .25):
            x = np.zeros(150*sr,dtype=np.float32)
            for b in indices:
                start = round((b*.5 + (delay if b >= 192 else 0))*sr)
                x[start:start+len(kick)] = kick
            peaks = evaluate_pillar1_temporal(x,x,sr,120.)[-1]
            self.assertAlmostEqual(return_error_ms(peaks, indices, 120., 192), delay*1000, delta=1)
