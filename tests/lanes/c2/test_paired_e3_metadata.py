"""Metadata controls for overlap identity and complete optimizer-step coverage."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c2'))
from verify_paired_e3 import compare_traces


class PairedNativeTrace(unittest.TestCase):
    def setUp(self):
        self.trace = [dict(step=step, samples=[dict(source_id='source', variant_id='variant',
                     chunk_index=0, start_sample=880640, frames=96)]) for step in [1, 2]]

    def test_equal_native_coordinates(self):
        compare_traces(self.trace, copy.deepcopy(self.trace), 2, 1)

    def test_same_waveform_origin_cannot_hide_different_native_chunk(self):
        changed = copy.deepcopy(self.trace)
        changed[0]['samples'][0]['chunk_index'] = 1
        with self.assertRaisesRegex(ValueError, 'native chunk'):
            compare_traces(self.trace, changed, 2, 1)
        del changed[0]['samples'][0]['chunk_index']
        with self.assertRaisesRegex(ValueError, 'explicit'):
            compare_traces(self.trace, changed, 2, 1)

    def test_resume_gap_duplicate_and_reordering_rejected(self):
        for changed in [self.trace[:1], [self.trace[0], self.trace[0]], list(reversed(self.trace))]:
            with self.subTest(changed=changed), self.assertRaisesRegex(ValueError, 'optimizer step'):
                compare_traces(self.trace, changed, 2, 1)

    def test_microbatch_count_cannot_change(self):
        changed = copy.deepcopy(self.trace)
        changed[1]['samples'].append(copy.deepcopy(changed[1]['samples'][0]))
        with self.assertRaisesRegex(ValueError, 'accumulation'):
            compare_traces(self.trace, changed, 2, 1)


if __name__ == '__main__':
    unittest.main()
