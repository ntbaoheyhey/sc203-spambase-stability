"""Synthetic integrity and preservation checks for an expanded metadata mount."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from stage_expanded_metadata_v22 import restore_expanded
from stage_original_metadata_v22 import sha


class Expanded(unittest.TestCase):
    def fixture(self, root):
        source = root/'source'; source.mkdir()
        pins = []
        for name, body in [('a.json', b'1'), ('outputs/original/b.json', b'2')]:
            path = source/name; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(body)
            pins.append(dict(path=name, bytes=len(body), sha256=hashlib.sha256(body).hexdigest()))
        listing = root/'members.json'
        listing.write_text(json.dumps(dict(schema='sc203-original-train-dev-metadata-v22',
            scientific_metric_calls=0, model_files=0, audio_files=0, files=pins)))
        return source, listing, dict(sha256=sha(listing)), root/'output'

    def test_restore_and_reuse_preserve_source_and_destination(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.fixture(Path(tmp)); source_mtime = (args[0]/'a.json').stat().st_mtime_ns
            self.assertEqual(restore_expanded(*args)['created'], 2)
            target_mtime = (args[3]/'a.json').stat().st_mtime_ns
            self.assertEqual(restore_expanded(*args)['reused'], 2)
            self.assertEqual((args[0]/'a.json').stat().st_mtime_ns, source_mtime)
            self.assertEqual((args[3]/'a.json').stat().st_mtime_ns, target_mtime)

    def test_missing_extra_corrupt_source_refused_before_writes(self):
        for mode in ('missing', 'extra', 'corrupt'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp:
                args = self.fixture(Path(tmp))
                if mode == 'missing': (args[0]/'a.json').unlink()
                elif mode == 'extra': (args[0]/'extra.json').write_text('3')
                else: (args[0]/'a.json').write_text('9')
                with self.assertRaises(ValueError): restore_expanded(*args)
                self.assertFalse(args[3].exists())

    def test_conflicting_destination_retains_evidence_without_partial_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.fixture(Path(tmp)); target = args[3]/'outputs/original/b.json'
            target.parent.mkdir(parents=True); target.write_bytes(b'original')
            with self.assertRaisesRegex(ValueError, 'Existing evidence'): restore_expanded(*args)
            self.assertEqual(target.read_bytes(), b'original')
            self.assertFalse((args[3]/'a.json').exists())

    def test_symlink_in_source_and_destination_refused(self):
        for mode in ('source', 'destination'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp:
                args = self.fixture(Path(tmp))
                if mode == 'source': (args[0]/'link').symlink_to(args[1])
                else:
                    args[3].mkdir(); (args[3]/'a.json').symlink_to(args[0]/'a.json')
                with self.assertRaises(ValueError): restore_expanded(*args)

    def test_manifest_hash_and_duplicate_and_traversal_refused(self):
        for mode in ('hash', 'duplicate', 'traversal', 'audio'):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp:
                args = self.fixture(Path(tmp)); record = json.loads(args[1].read_text())
                if mode == 'duplicate': record['files'].append(record['files'][0])
                elif mode == 'traversal': record['files'][0]['path'] = '../a.json'
                elif mode == 'audio': record['files'][0]['path'] = 'a.wav'
                else: record['schema'] = 'changed'
                args[1].write_text(json.dumps(record))
                if mode != 'hash': args[2]['sha256'] = sha(args[1])
                with self.assertRaises(ValueError): restore_expanded(*args)
                self.assertFalse(args[3].exists())

    def test_root_stop_refuses_before_writes(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = self.fixture(Path(tmp)); args[3].mkdir(); (args[3]/'STOP').write_text('stop')
            with self.assertRaisesRegex(ValueError, 'Root STOP'): restore_expanded(*args)
            self.assertFalse((args[3]/'a.json').exists())


if __name__ == '__main__':
    unittest.main()
