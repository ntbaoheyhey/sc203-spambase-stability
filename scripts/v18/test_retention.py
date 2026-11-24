"""Generated audio tests of the original retention path, without any scorer."""
import hashlib
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

import numpy as np
from b1_memory_selection import MemorySelection, pcm_buffer
from b1_frozen_test import atomic_json
from b1_score_cache import hash_value
from retain_validation import prepare_retention_parent


class RetentionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir='.qa', prefix='v18-retention-fixture-')
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        (root/'renders').mkdir()
        spec = dict(sample_id='synthetic-retention', branch='B1-0')
        self.wave = np.stack([np.linspace(-1.2, 1.2, 4096), np.linspace(.7, -.5, 4096)], axis=1)
        raw, _ = pcm_buffer(self.wave)
        self.receipt = dict(pcm_sha256=hashlib.sha256(raw).hexdigest(), generated=True)
        (root/'renders'/(hash_value(spec)+'.json')).write_text(json.dumps(self.receipt))
        def forbid(*args, **kwargs):
            raise AssertionError('No metric call permitted')
        self.engine = SimpleNamespace(directory=root,
            specification=lambda *args:spec,
            materialize=lambda *args:(self.wave, raw, None, self.receipt, False),
            write=atomic_json, evaluate=forbid, predictor=forbid)
        self.parent = root/'selected-artifacts'
        self.dest = self.parent/'synthetic-retention'

    def retain(self):
        return MemorySelection.retain(self.engine, self.dest, 'synthetic-retention', 'B1-0', {})

    def test_reproduce_then_retain_exact_pcm(self):
        with self.assertRaises(FileNotFoundError):
            self.retain()
        self.assertFalse(self.dest.exists())
        prepare_retention_parent(self.parent)
        result = self.retain()
        self.assertFalse(result['rescored'])
        self.assertEqual(hashlib.sha256((self.dest/'audio.wav').read_bytes()).hexdigest(), self.receipt['pcm_sha256'])
        self.assertTrue(result['all_float_and_pcm_hashes_match'])

    def test_existing_sample_still_refused(self):
        prepare_retention_parent(self.parent)
        self.dest.mkdir()
        sentinel = self.dest/'intent.json'
        sentinel.write_text('incomplete existing artifact')
        with self.assertRaises(FileExistsError):
            self.retain()
        self.assertEqual(sentinel.read_text(), 'incomplete existing artifact')

    def test_changed_render_still_refused(self):
        prepare_retention_parent(self.parent)
        self.engine.materialize = lambda *args:(self.wave, b'', None, dict(changed=True), False)
        with self.assertRaisesRegex(RuntimeError, 'does not match trial'):
            self.retain()
        self.assertFalse(self.dest.exists())


if __name__ == '__main__':
    unittest.main()
