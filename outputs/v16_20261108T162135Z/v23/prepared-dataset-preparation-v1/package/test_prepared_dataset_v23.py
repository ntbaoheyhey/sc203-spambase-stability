import copy
from pathlib import Path
import tempfile
import unittest
from prepared_dataset_worker_v23 import member_pins, relative


def fixture():
    return dict(status='PREPARED_EXACT_F0_WINDOWS_AND_ORIGINAL_EC', official_split='train',
                new_encodings=0, metric_calls=0, model_calls=0,
                training=dict(seed=20261111, max_steps=77, batch_size=4, latent_window=64),
                window_records=[dict(identity=dict(step=s, index=i),
                                     files={k: dict(path=f'{s}/{i}/{k}.npy') for k in ('X', 'C', 'EC')})
                                for s in range(1, 78) for i in range(4)],
                full_ec=[dict(source_id=str(i), path=f'full-EC/{i}.npy') for i in range(570)])


class PreparedDatasetContracts(unittest.TestCase):
    def test_original_support(self):
        self.assertEqual(len(member_pins(fixture())), 1494)

    def test_rejects_nontrain(self):
        m = fixture()
        m['official_split'] = 'test'
        with self.assertRaises(ValueError):
            member_pins(m)

    def test_rejects_duplicate_step(self):
        m = fixture()
        m['window_records'][-1] = copy.deepcopy(m['window_records'][0])
        with self.assertRaises(ValueError):
            member_pins(m)

    def test_rejects_changed_seed(self):
        m = fixture()
        m['training']['seed'] += 1
        with self.assertRaises(ValueError):
            member_pins(m)

    def test_rejects_missing_clean_latent(self):
        m = fixture()
        m['full_ec'].pop()
        with self.assertRaises(ValueError):
            member_pins(m)

    def test_rejects_duplicate_member(self):
        m = fixture()
        m['full_ec'][0]['path'] = m['window_records'][0]['files']['X']['path']
        with self.assertRaises(ValueError):
            member_pins(m)

    def test_rejects_traversal_and_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'ok').write_text('original')
            self.assertEqual(relative(root, 'ok').read_text(), 'original')
            (root / 'link').symlink_to(root / 'ok')
            for name in ('../ok', '/ok', 'missing', 'link'):
                with self.subTest(name=name), self.assertRaises(ValueError):
                    relative(root, name)
