"""Protect source identity and campaign boundaries before scientific jobs."""
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[3]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / ('scripts/lanes/c3/' + name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class MetadataGuards(unittest.TestCase):
    def test_groups_are_not_zipped_with_effects(self):
        splits = load('splits_v33')
        item = dict(id='123_deg5', input_sr=44100, gt_sr=44100,
                    meta=dict(source_id='123', split='train', vocalinstrumental='vocal',
                              clip_start=12, clip_end=42, prompt='repair',
                              degradations=['EQ', 'Reverb'], degradations_specifics=['real', 'mic'],
                              hidden_clipping=[False, 0], scores={'Production Quality': 9.99}))
        row = splits.row_from_metadata(item, {'path': 'fixture.json'}, 0, b'fixture')
        self.assertEqual(row['groups'], ['Reverb', 'EQ'])
        self.assertNotIn('scores', row)
        item['meta']['source_id'] = '999'
        with self.assertRaises(AssertionError):
            splits.row_from_metadata(item, {'path': 'fixture.json'}, 0, b'fixture')

    def test_old_packages_including_bootstrap_cannot_be_submitted(self):
        guard = load('guard_c3')
        self.assertFalse(guard.current_campaign_allowed({'bootstrap': True, 'status': 'PREPARED'}))
        self.assertFalse(guard.current_campaign_allowed({'campaign': 'v32', 'task': 'D.2'}))
        self.assertFalse(guard.current_campaign_allowed({'campaign': 'v33', 'task': 'OFFICIAL'}))
        self.assertTrue(guard.current_campaign_allowed({'campaign': 'v33', 'task': 'D.2'}))


if __name__ == '__main__':
    unittest.main()
