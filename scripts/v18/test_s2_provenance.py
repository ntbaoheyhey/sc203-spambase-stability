"""Generated content identities only; no official score or evaluator call."""
import copy
from pathlib import Path
import tempfile
import unittest
from common import artifact
from b1_collected_evidence import EvidenceReader, verify_metric_input


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir='.qa', prefix='v18-provenance-')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.a = self.pin('sample-deg3.bin', b'generated-identical-content')
        self.b = self.pin('sample-deg4.bin', b'generated-identical-content')

    def pin(self, name, raw):
        path = self.root/name
        path.write_bytes(raw)
        return artifact(path)

    def test_reproduce_path_refusal_then_verify_both_files(self):
        self.assertNotEqual(self.a, self.b)  # The original equality check refused this.
        reader = EvidenceReader()
        verify_metric_input(reader, self.a, self.b)
        self.assertEqual(set(reader.pins), {self.a['path'], self.b['path']})

    def test_exact_original_pin_still_accepted(self):
        verify_metric_input(EvidenceReader(), self.a, self.a)

    def test_distinct_bytes_refused(self):
        bad = self.pin('different.bin', b'different-generated-content')
        with self.assertRaisesRegex(ValueError, 'content differs'):
            verify_metric_input(EvidenceReader(), self.a, bad)

    def test_tampered_recorded_file_refused(self):
        Path(self.a['path']).write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'hash differs'):
            verify_metric_input(EvidenceReader(), self.a, self.b)

    def test_tampered_expected_file_refused(self):
        Path(self.b['path']).write_bytes(b'tampered')
        with self.assertRaisesRegex(ValueError, 'hash differs'):
            verify_metric_input(EvidenceReader(), self.a, self.b)

    def test_reference_presence_stays_exact(self):
        verify_metric_input(EvidenceReader(), None, None)
        for a,b in ((None,self.a),(self.a,None)):
            with self.assertRaisesRegex(ValueError, 'presence differs'):
                verify_metric_input(EvidenceReader(), a, b)

    def test_nonportable_alias_refused(self):
        bad = dict(self.a, path='../outside.bin')
        with self.assertRaisesRegex(ValueError, 'Portable'):
            verify_metric_input(EvidenceReader(), bad, self.b)


if __name__ == '__main__':
    unittest.main()
