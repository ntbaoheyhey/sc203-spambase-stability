"""Metadata-only tests against C3's immutable request validator."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location('c2_request', ROOT/'src/lanes/c2/iad/c3_request.py')
request = importlib.util.module_from_spec(spec)
spec.loader.exec_module(request)


class Transport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        checkout = ROOT.parent/'lane-c3-verify'
        raw = subprocess.check_output(['git', 'show', request.C3_SCORER_PIN+
            ':src/lanes/c3/eval/manifest_v33.py'], cwd=checkout)
        cls.c3 = {}
        exec(compile(raw, 'pinned_C3_manifest_v33.py', 'exec'), cls.c3)
        cls.c3_sha256 = hashlib.sha256(raw).hexdigest()
        canonical = subprocess.check_output(['git', 'show', request.C3_SCORER_PIN+
            ':outputs/lanes/c3/splits_v33/DEV_FIT_rows.jsonl'], cwd=checkout)
        cls.canonical = json.loads(canonical.splitlines()[0])

    def fixture(self, root):
        record = dict(self.canonical, split_lock_sha256='a'*64, channels=2,
                      frames=1323000, score_support=[0,1320960],
                      C_flac_sha256='b'*64, C_pcm_float32_sha256='c'*64,
                      X_flac_sha256='d'*64, X_pcm_float32_sha256='e'*64,
                      files=[dict(name='C.flac', sha256='b'*64, bytes=1),
                             dict(name='X.flac', sha256='d'*64, bytes=1)])
        path = root/'items'/record['row_id']/'record.json'
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(record))
        return record

    def test_request_accepted_by_pinned_c3(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); record = self.fixture(root)
            item = request.reference_item(root, record, self.canonical, 'a'*64)
            item['arms']['C_ORACLE_ROUNDTRIP'] = dict(path='iad-render/items/oracle.wav',
                                                      sha256='f'*64, pcm_float32_sha256='0'*64)
            spec = request.scoring_request([item], ['C_ORACLE_ROUNDTRIP'], split_lock_sha256='a'*64,
                kernel_sources=['sirvesta128/sc203-c2-render'], provenance={'synthetic_metadata_only': True})
            self.c3['validate_request'](spec, {item['row_id']: self.canonical})
            self.assertFalse(spec['gate_eligible'])
            changed = copy.deepcopy(spec); changed['items'][0]['prompt'] += ' changed'
            with self.assertRaises(AssertionError):
                self.c3['validate_request'](changed, {item['row_id']: self.canonical})

    def test_reference_hash_and_identity(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); record = self.fixture(root)
            # No audio file is present: packaging references must not feed X into DFT0.
            item = request.reference_item(root, record, self.canonical, 'a'*64)
            path = root/'items'/record['row_id']/'record.json'
            self.assertEqual(item['reference_record']['sha256'], request.digest(path))
            with self.assertRaises(ValueError):
                request.reference_item(root, record, self.canonical, '1'*64)
            bad = dict(record, frames=1320960)
            with self.assertRaises(ValueError):
                request.reference_item(root, bad, self.canonical, 'a'*64)
            path.write_text(json.dumps(dict(record, prompt='tampered')))
            with self.assertRaises(ValueError):
                request.reference_item(root, record, self.canonical, 'a'*64)

    def test_paths_and_membership(self):
        for path in ('../audio.wav', '/audio.wav', ''):
            with self.assertRaises(ValueError): request.relative_path(path)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'membership.jsonl'
            path.write_text(json.dumps(self.canonical)+'\n')
            self.assertIn(self.canonical['row_id'], request.load_membership(path,request.digest(path)))
            with self.assertRaises(ValueError): request.load_membership(path,'0'*64)
            path.write_text(json.dumps(dict(self.canonical,split='DEV_GATE'))+'\n')
            with self.assertRaises(ValueError): request.load_membership(path,request.digest(path))


if __name__ == '__main__':
    unittest.main()
