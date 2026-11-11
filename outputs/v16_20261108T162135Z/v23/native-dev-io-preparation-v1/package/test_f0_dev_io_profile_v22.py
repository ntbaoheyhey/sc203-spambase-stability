"""I/O profiling cannot admit model work, mixed splits or changed partitions."""
import copy
import unittest
from unittest.mock import patch
from f0_dev_io_worker_v22 import verify_profile_metadata


class DevIOBoundaryTests(unittest.TestCase):
    def fixture(self):
        rows = [dict(id=str(i)+'_deg'+str(j), source_id=str(i), role='fgd-dev', official_split='train')
                for i in range(64) for j in range(1, 8)]
        manifest = dict(role='fgd-dev', sources=64, rows=rows)
        pin = dict(path='manifest', sha256='a'*64)
        jobs = [dict(index=i+1, sample_ids=[r['id'] for r in rows[i*28:(i+1)*28]]) for i in range(16)]
        plan = dict(manifest=pin, jobs=jobs)
        groups = [dict(index=j['index'], rows=[r for r in rows if r['id'] in j['sample_ids']]) for j in jobs]
        spec = dict(model_calls=0, metric_calls=0, training_steps=0, fresh_test=False, selection=False,
                    phase_r_audit={}, phase_r_analysis={}, manifest=pin, whole_source_plan={'path':'plan'},
                    groups=groups, baseline_owners=[])
        return spec, manifest, plan

    def check(self, mutation=None):
        spec, manifest, plan = self.fixture()
        if mutation:
            mutation(spec, manifest, plan)
        with patch('sonic_panel.fgd_contracts.require_codec_branch') as gate, \
             patch('sonic_panel.fgd_contracts.pinned_json', side_effect=lambda p: manifest if p['path']=='manifest' else plan):
            value = verify_profile_metadata(spec)
        return value

    def test_valid_partition_is_metadata_only(self):
        self.assertEqual(self.check(), [])

    def test_model_or_metric_use_is_refused(self):
        for field in ('model_calls', 'metric_calls', 'training_steps'):
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.check(lambda s,m,p: s.update({field:1}))

    def test_official_test_rejected(self):
        with self.assertRaises(ValueError):
            self.check(lambda s,m,p: m['rows'][0].update(official_split='test'))

    def test_partial_partition_rejected(self):
        with self.assertRaises(ValueError):
            self.check(lambda s,m,p: s['groups'][0]['rows'].pop())

    def test_duplicate_partition_rejected(self):
        with self.assertRaises(ValueError):
            self.check(lambda s,m,p: s['groups'].__setitem__(1, copy.deepcopy(s['groups'][0])))

    def test_changed_source_metadata_rejected(self):
        def change(s,m,p):
            s['groups'][0]['rows'][0] = dict(s['groups'][0]['rows'][0], source_id='foreign')
        with self.assertRaises(ValueError):
            self.check(change)


if __name__ == '__main__':
    unittest.main()
