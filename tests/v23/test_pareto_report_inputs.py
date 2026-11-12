"""Synthetic report transport tests, run only in the Kaggle certificate."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from sonic_panel.pareto_report_inputs import (
    baseline_cells, cell, exact_json, f0_cells, metadata, parallel_cells, serial_cells,
)

H = lambda value: hashlib.sha256(str(value).encode()).hexdigest()
RUNTIME, VISQOL = H('runtime'), {'build': 'synthetic'}


def manifest():
    return dict(role='fgd-dev', sources=64, rows=[
        dict(id=f'{s}_{v}', source_id=str(s), official_split='train', role='fgd-dev',
             specifics=['clip']) for s in range(64) for v in range(7)])


def row():
    return dict(sample_id='0_0', source_id='0', official_split='train', role='fgd-dev',
                attributes=['clip'], clean_sha256=H('clean'))


class Contracts(unittest.TestCase):
    def test_exact_file_hash_and_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'result.json'
            p.write_text('{"ok":true}')
            digest = hashlib.sha256(p.read_bytes()).hexdigest()
            self.assertEqual(exact_json(tmp, 'result.json', digest), {'ok': True})
            for name, wanted in [('../result.json', digest), ('result.json', H('wrong'))]:
                with self.assertRaises(ValueError):
                    exact_json(tmp, name, wanted)
            link = Path(tmp) / 'alias.json'
            link.symlink_to(p)
            with self.assertRaises(ValueError):
                exact_json(tmp, 'alias.json', digest)

    def test_source_support_and_split(self):
        m = manifest()
        self.assertEqual(len(metadata(m)), 448)
        m['rows'][-1]['official_split'] = 'test'
        with self.assertRaises(ValueError):
            metadata(m)
        m = manifest()
        m['rows'][-1] = m['rows'][0]
        with self.assertRaises(ValueError):
            metadata(m)

    def test_baseline_endpoints_and_arms(self):
        r = row()
        branches = ['input', 'sonicmaster', 'M1', 'B1-0']
        r['audio_hashes'] = {b: H(b) for b in branches}
        r['scores'] = {b: dict(ssim=0.6, pq=7.0, kl_x1000=-0.001,
                              visqol={'value': 4.0}) for b in branches}
        report = dict(status='COMPLETE_FIXED_TRAIN_DEV_BASELINES', selection=False,
                      fresh_test_accessed=False, rows=[r])
        cells = baseline_cells(report, manifest(), RUNTIME, VISQOL)
        self.assertEqual([(c['system'], c['alpha_index']) for c in cells],
                         [('blend', 0), ('blend', 10), ('M1', None), ('B1-0', None)])
        self.assertEqual(cells[0]['reported']['kl_x1000'], -0.001)
        report['rows'].append(r)
        with self.assertRaises(ValueError):
            baseline_cells(report, manifest(), RUNTIME, VISQOL)

    def test_serial_grid_and_clipping(self):
        r = row()
        r['waves'] = {str(i): dict(alpha_index=i, export='PCM_16', clipped_samples=0,
                                  arithmetic='float64 decoded original PCM16', sha256=H(i))
                      for i in range(1, 10)}
        r['scores'] = {str(i): dict(ssim=0.6, pq=7, kl_x1000=0.1, visqol=4)
                       for i in range(1, 10)}
        p = dict(status='COMPLETE_FIXED_TRAIN_DEV_BLEND_FRONTIER', selection=False,
                 fresh_test_accessed=False, rows=[r])
        self.assertEqual(len(serial_cells(p, manifest(), RUNTIME, VISQOL)), 9)
        r['waves']['3']['clipped_samples'] = 1
        with self.assertRaises(ValueError):
            serial_cells(p, manifest(), RUNTIME, VISQOL)

    def test_f0_arm_specific_schema(self):
        for arm in ['FGD', 'DFT']:
            label = 'oracle' if arm == 'FGD' else 'dft'
            r = row()
            r.update(training_target='C', checkpoint_selected_on_dev=False,
                     scores={label: dict(ssim=0.6, visqol=4.0)},
                     render_pairing=({'rendered_hashes': {'oracle': H('FGD')}} if arm == 'FGD'
                                     else {'rendered_sha256': H('DFT')}))
            status = 'COMPLETE_F0_ORACLE_DEV' if arm == 'FGD' else 'COMPLETE_DFT_F0_ORACLE_DEV'
            p = dict(status=status, metric_binding=RUNTIME, selection=False,
                     fresh_test_accessed=False, rows=[r])
            cells = f0_cells(p, manifest(), RUNTIME, VISQOL, arm)
            self.assertEqual(cells[0]['audio_sha256'], H(arm))
            self.assertEqual(cells[0]['system'], arm)
            r['checkpoint_selected_on_dev'] = True
            with self.assertRaises(ValueError):
                f0_cells(p, manifest(), RUNTIME, VISQOL, arm)

    def plan(self):
        requests = []
        for i in range(1, 10):
            c = cell(manifest()['rows'][0], 'blend', H(i), H('clean'), RUNTIME, VISQOL, i)
            for kind, binding in c['requests'].items():
                requests.append(dict(**binding, uses=[dict(sample_id='0_0', alpha_index=i, kind=kind)]))
        return dict(status='PREPARED_DISJOINT_REQUEST_PLAN', alpha_indices=list(range(1, 10)),
                    samples=1, runtime=RUNTIME, visqol=VISQOL, requests=requests)

    def test_parallel_plan_requests(self):
        p = self.plan()
        self.assertEqual(len(parallel_cells(p, manifest())), 9)
        p['requests'][0]['request']['audio'] = H('changed')
        with self.assertRaises(ValueError):
            parallel_cells(p, manifest())

    def test_parallel_duplicate_or_missing_family(self):
        p = self.plan()
        p['requests'].append(copy.deepcopy(p['requests'][0]))
        with self.assertRaises(ValueError):
            parallel_cells(p, manifest())
        p = self.plan()
        p['requests'].pop()
        with self.assertRaises(ValueError):
            parallel_cells(p, manifest())

    def test_unknown_arm_and_changed_attributes(self):
        with self.assertRaises(ValueError):
            cell(manifest()['rows'][0], 'new-arm', H('a'), H('c'), RUNTIME, VISQOL)
        p = self.plan()
        p['requests'][0]['request']['attributes'] = ['eq']
        with self.assertRaises(ValueError):
            parallel_cells(p, manifest())
