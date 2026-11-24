"""Privacy and existing collaborator rights must survive a viewer addition."""
import copy
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts/lanes/c3'))
from grant_dataset_viewers_v33 import add_readers


class DatasetViewerSettingsTests(unittest.TestCase):
    def test_existing_editors_groups_and_metadata_are_preserved(self):
        info = dict(isPrivate=True, title='SC203 cache', description='Original license',
                    licenses=[dict(name='other')], data=[dict(name='weights', description='pin')],
                    collaborators=[dict(username='existing', role='WRITER'),
                                   dict(groupSlug='research', role='ADMIN')])
        original = copy.deepcopy(info)
        result = add_readers(info, ['existing', 'new', 'new'])
        self.assertEqual(info, original)
        self.assertEqual(result['collaborators'], original['collaborators'] + [dict(username='new', role='READER')])
        for field in ('isPrivate', 'title', 'description', 'licenses', 'data'):
            self.assertEqual(result[field], original[field])

    def test_public_or_undeclared_visibility_is_rejected(self):
        with self.assertRaises(AssertionError):
            add_readers(dict(isPrivate=False), ['new'])
        with self.assertRaises(KeyError):
            add_readers({}, ['new'])


if __name__ == '__main__':
    unittest.main()
