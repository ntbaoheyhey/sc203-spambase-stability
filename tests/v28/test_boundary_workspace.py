"""Kaggle-only orchestration tests; no project audio or metric model calls."""
from pathlib import Path
import hashlib
import json
import os
import tempfile
import unittest
from unittest.mock import patch
from boundary_score_worker import score_support


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        assert Path('/kaggle/input').exists()
        self.origin = Path.cwd(); self.temp = tempfile.TemporaryDirectory(); os.chdir(self.temp.name)
        self.spec = dict(source_ids=['a', 'b', 'c', 'd'], cohort_sha256='cohort', arms=['C', 'B645', 'Z646'])

    def tearDown(self):
        os.chdir(self.origin); self.temp.cleanup()

    def fake_score(self, spec):
        out = Path(spec['output_root']); out.mkdir(parents=True)
        with Path('metric-setup.json').open('x') as f: json.dump(dict(binding='pinned'), f)
        result = dict(status='COMPLETE_FRESH_PAIRED_SCORE_PART', n_sources=4,
            source_ids=spec['source_ids'], cohort_sha256=spec['cohort_sha256'], arms=spec['arms'],
            support_id=spec['support_id'], support_frames=spec['support_frames'], files=[])
        (out/'result.json').write_text(json.dumps(result))

    def test_two_supports_keep_both_setup_receipts(self):
        with patch('boundary_score_worker.paired_main', side_effect=self.fake_score) as worker:
            for name, frames in [('common', 1320960), ('full', 1323000)]:
                score_support(self.spec, name, frames, Path('boundary-score'))
                self.assertTrue(Path('boundary-score', name, 'metric-setup.json').exists())
                self.assertFalse(Path('metric-setup.json').exists())
            self.assertEqual(worker.call_count, 2)

    def test_completed_support_reused_without_metric_calls(self):
        self.fake_score(dict(self.spec, output_root='input/old/boundary-score/common', support_id='common', support_frames=1320960))
        Path('metric-setup.json').rename('input/old/setup-receipt.json')
        p = Path('input/old/boundary-score/common/result.json'); digest = hashlib.sha256(p.read_bytes()).hexdigest()
        spec = dict(self.spec, reuse_supports=dict(common=dict(result_path='boundary-score/common/result.json', sha256=digest)))
        with patch('boundary_score_worker.paired_main', side_effect=self.fake_score) as worker:
            score_support(spec, 'common', 1320960, Path('boundary-score'), Path('input'))
            score_support(spec, 'full', 1323000, Path('boundary-score'), Path('input'))
            self.assertEqual(worker.call_count, 1)
        self.assertEqual(hashlib.sha256(Path('boundary-score/common/result.json').read_bytes()).hexdigest(), digest)

    def test_reuse_requires_pinned_result(self):
        spec = dict(self.spec, reuse_supports=dict(common=dict(result_path='boundary-score/common/result.json', sha256='wrong')))
        with patch('boundary_score_worker.paired_main') as worker:
            with self.assertRaises(AssertionError): score_support(spec, 'common', 1320960, Path('boundary-score'), Path('input'))
            worker.assert_not_called()


if __name__ == '__main__': unittest.main()
