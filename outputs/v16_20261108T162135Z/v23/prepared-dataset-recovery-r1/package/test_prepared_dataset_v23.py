import copy
from pathlib import Path
import tempfile
import unittest
import hashlib
from prepared_dataset_worker_v23 import member_pins, relative, original_replay


def fixture():
    return dict(status='PREPARED_EXACT_F0_WINDOWS_AND_ORIGINAL_EC', official_split='train',
                new_encodings=0, metric_calls=0, model_calls=0,
                training=dict(seed=20261111, max_steps=77, batch_size=4, latent_window=64),
                window_records=[dict(identity=dict(step=s, index=i),
                                     files={k: dict(path=f'{s}/{i}/{k}.npy') for k in ('X', 'C', 'EC')})
                                for s in range(1, 78) for i in range(4)],
                full_ec=[dict(source_id=str(i), path=f'full-EC/{i}.npy') for i in range(570)])


class PreparedDatasetContracts(unittest.TestCase):
    def mounted(self, root):
        target = Path(root) / 'notebooks/owner/slug/f0-sampler-replay/result.json'
        target.parent.mkdir(parents=True)
        target.write_text('{"original": true}')
        pin = dict(bytes=target.stat().st_size, sha256=hashlib.sha256(target.read_bytes()).hexdigest())
        return target, pin

    def test_nested_original_owner(self):
        with tempfile.TemporaryDirectory() as root:
            target, pin = self.mounted(root)
            self.assertEqual(original_replay(root, 'owner/slug', pin), (target, {'original': True}))

    def test_shallow_path_is_not_original(self):
        with tempfile.TemporaryDirectory() as root:
            target, pin = self.mounted(root)
            shallow = Path(root) / 'slug/f0-sampler-replay'
            shallow.mkdir(parents=True)
            target.rename(shallow / 'result.json')
            with self.assertRaises(ValueError):
                original_replay(root, 'owner/slug', pin)

    def test_wrong_owner_is_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            _, pin = self.mounted(root)
            with self.assertRaises(ValueError):
                original_replay(root, 'other/slug', pin)

    def test_changed_original_result(self):
        with tempfile.TemporaryDirectory() as root:
            target, pin = self.mounted(root)
            target.write_text('{"original":false}')
            with self.assertRaises(ValueError):
                original_replay(root, 'owner/slug', pin)

    def test_linked_owner_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            target, pin = self.mounted(root)
            (Path(root) / 'notebooks/alias').symlink_to(target.parents[2])
            with self.assertRaises(ValueError):
                original_replay(root, 'alias/slug', pin)

    def test_unsafe_owner_rejected(self):
        with tempfile.TemporaryDirectory() as root:
            _, pin = self.mounted(root)
            for ref in ('../slug', 'owner/../slug', '/owner/slug'):
                with self.subTest(ref=ref), self.assertRaises(ValueError):
                    original_replay(root, ref, pin)

    def test_unbound_duplicate_ignored(self):
        with tempfile.TemporaryDirectory() as root:
            target, pin = self.mounted(root)
            duplicate = Path(root) / 'notebooks/another/slug/f0-sampler-replay/result.json'
            duplicate.parent.mkdir(parents=True)
            duplicate.write_bytes(target.read_bytes())
            self.assertEqual(original_replay(root, 'owner/slug', pin)[0], target)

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
