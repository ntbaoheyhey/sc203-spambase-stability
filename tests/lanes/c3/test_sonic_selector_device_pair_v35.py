"""Check the C1-203 process topology, attribution and frozen input without a Kaggle run."""
import ast
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
import zlib

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c3'))
from kaggle_v34 import program
from prepare_c2_selector_pr5_v35 import build, ORIGINAL_REF, ORIGINAL_SPEC_SHA, PAIR_REF, PAIR_WORKER, WORKER_SHA


def packed_spec(source):
    blobs = [node.args[0].value for node in ast.walk(ast.parse(source)) if isinstance(node, ast.Call)
             and isinstance(node.func, ast.Attribute) and node.func.attr == 'b64decode']
    if len(blobs) != 1:
        raise AssertionError('Expected a single embedded specification')
    return json.loads(zlib.decompress(base64.b64decode(blobs[0])))


class DevicePair(unittest.TestCase):
    def test_inner_pr5_is_the_issued_worker_with_only_producer_identity_changed(self):
        outer, package = build(PAIR_REF)
        job = packed_spec(outer)
        self.assertEqual(hashlib.sha256(outer).hexdigest(), package['source_sha256'])
        self.assertEqual(hashlib.sha256(job['observer_source'].encode()).hexdigest(), package['observer_sha256'])
        inner = job['frozen_source'].encode()
        self.assertEqual(hashlib.sha256(inner).hexdigest(), package['frozen_source_sha256'])
        worker = inner.rsplit(b"\nif __name__ == '__main__':\n", 1)[0]
        self.assertEqual(hashlib.sha256(worker).hexdigest(), WORKER_SHA)
        spec = packed_spec(inner)
        self.assertEqual((spec['ref'], spec['offline_bootstrap']['account']), (PAIR_REF, 'hngnguynqucc'))
        self.assertEqual(len(spec['items']), 168)
        spec['ref'] = ORIGINAL_REF
        spec['offline_bootstrap']['account'] = ORIGINAL_REF.split('/')[0]
        raw = json.dumps(spec, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), ORIGINAL_SPEC_SHA)

    def test_real_process_pair_and_attribution_for_both_frozen_exits(self):
        # The stub represents the two exits of the already tested PR5 hardware gate.
        # The probe itself uses actual processes. The empty mask is confined to this test.
        for started in (False, True):
            with self.subTest(started=started), TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / 'input').mkdir()
                work = root / 'working'
                out = work / 'selector_pr5'
                out.mkdir(parents=True)
                old = b'{"previous_manifest": true}\n'
                if not started:
                    (out / 'manifest.json').write_bytes(old)
                check = dict(ref=PAIR_REF, version=1, started_pr5=started, allocation_check_s=2.25)
                manifest = dict(ref=PAIR_REF, version=1, n_ready=168, pr5_worker_wall_s=11.5)
                source = ("from pathlib import Path\n"
                          f"Path('selector_pr5/hardware_check.json').write_text({json.dumps(check)!r})\n")
                if started:
                    source += f"Path('selector_pr5/manifest.json').write_text({json.dumps(manifest)!r})\n"
                spec = dict(ref=PAIR_REF, version=1, frozen_source=source, observer_source=PAIR_WORKER.read_text(),
                            frozen_source_sha256=hashlib.sha256(source.encode()).hexdigest())
                path = root / 'run.py'
                path.write_text(program(PAIR_WORKER, spec, 'selector_pr5'))
                env = dict(os.environ, CUDA_VISIBLE_DEVICES='')
                subprocess.run([sys.executable, str(path)], cwd=work, env=env, check=True, timeout=185,
                               capture_output=True, text=True)
                report = json.loads((out / 'device_pair.json').read_bytes())
                parent, child, pr5 = (report[key] for key in ('parent', 'child', 'pr5_entry'))
                self.assertEqual(parent['ppid'], report['launcher']['pid'])
                self.assertEqual(child['ppid'], parent['pid'])
                self.assertNotEqual(child['pid'], parent['pid'])
                self.assertEqual(pr5['pid'], parent['pid'])
                for part in (parent, child, pr5):
                    self.assertEqual((part['ref'], part['version'], part['attempt_id']),
                                     (PAIR_REF, 1, report['attempt_id']))
                    self.assertEqual(part['cuda_visible_devices_at_entry'], '')
                for part in (parent, child):
                    self.assertTrue({'driver_devices','cuda_devices','torch_version','cuda_version'} <= part.keys())
                self.assertEqual(report['pr5_exit_code'], 0)
                for name, original in [('hardware_check.json', check), ('manifest.json', manifest)]:
                    binding = report['original_outputs'][name]
                    issued = (out / name).read_bytes()
                    self.assertEqual(binding['issued_sha256'], hashlib.sha256(issued).hexdigest())
                    if name == 'manifest.json' and not started:
                        self.assertFalse(binding['bound'])
                        self.assertEqual(issued, old)
                    else:
                        self.assertTrue(binding['bound'])
                        self.assertEqual(json.loads(issued), dict(original, attempt_id=report['attempt_id']))
                        raw = (out / binding['raw_path']).read_bytes()
                        self.assertEqual(json.loads(raw), original)
                        self.assertEqual(binding['frozen_sha256'], hashlib.sha256(raw).hexdigest())
