"""Concurrent storage accounting regression tests; no scientific evaluations."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from b1_live_budget import LiveStudyBudget


class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir='.')
        self.root = Path(self.temp.name)
        self.output = self.root/'fixed'
        self.output.mkdir()
        (self.output/'audio').write_bytes(b'a'*8192)
        self.b = LiveStudyBudget.__new__(LiveStudyBudget)
        self.b.roots = dict(fixed_test=[self.output], validation=[self.root/'val'])
        self.b.device = self.root.stat().st_dev
        self.b.used = dict(fixed_test=0, validation=2000)
        self.b.limits = dict(fixed_test=100000, validation=10000)
        self.b.headroom = 10000
        self.b.minimum_free = None
        self.b.free = lambda: 110000

    def tearDown(self):
        self.temp.cleanup()

    def test_concurrent_growth_is_charged_once(self):
        result = self.b.capacity()
        self.assertGreater(self.b.used['fixed_test'], 0)
        self.assertEqual(self.b.used['validation'], 2000)
        self.assertLessEqual(result['required_free_bytes'], result['free_bytes'])
        self.assertEqual(len(self.b.concurrent_refreshes), 1)

    def test_unrelated_disk_loss_still_refuses(self):
        self.b.free = lambda: 100
        with self.assertRaisesRegex(RuntimeError, 'remaining capacity'):
            self.b.capacity()

    def test_external_category_limit_still_refuses(self):
        self.b.limits['fixed_test'] = 100
        self.b.free = lambda: 10
        with self.assertRaisesRegex(RuntimeError, 'Category capacity'):
            self.b.capacity()

    def test_reserved_validation_limit_still_refuses(self):
        self.b.used['validation'] = 10001
        with self.assertRaisesRegex(RuntimeError, 'Category capacity'):
            self.b.capacity()

    def test_missing_concurrent_file_refuses(self):
        with patch.object(Path, 'stat', side_effect=FileNotFoundError('concurrent rename')):
            with self.assertRaises(FileNotFoundError):
                self.b.capacity()


if __name__ == '__main__':
    unittest.main()
