import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from expansion.suno import plan, verify


class TestPlan(unittest.TestCase):
    def test_frozen_order(self):
        groups = list(plan())
        self.assertEqual(len(groups), 36)
        self.assertEqual([len(p['jobs']) for p in groups], [2, 1]*18)
        self.assertEqual(len({j['id'] for p in groups for j in p['jobs']}), 54)
        raw = (json.dumps(groups, ensure_ascii=False, indent=2)+'\n').encode()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         '9876cfd0f44319091cf58def4f33ccd2e9034e4ff9f22cb407c439676a119731')

    def test_no_coverage_from_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            statuses = [status for _, status in verify(Path(tmp))]
        self.assertEqual(statuses, ['missing']*54)
