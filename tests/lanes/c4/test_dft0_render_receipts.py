"""Metadata-only regression for existing E2 and prospective E3 receipt intake."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/lanes/c4'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_v33_dft0_render import native_latent_pins, verify_experiment_receipts
from test_v33_render import sonic_fixture


def existing_e2():
    folder = ROOT / 'outputs/lanes/c4/jobs/c4-v33-dft0-render-e2-p001-r1'
    manifest = json.loads((folder / 'manifest.json').read_text())
    contract = manifest['authority']['render_contract']
    renderer = json.loads((ROOT / 'outputs/lanes/c4/inputs/v33/dft0_renderer_delivery.json').read_text())
    rendered = json.loads((folder / 'collected/c4-v33-dft0-audio/manifest.json').read_text())
    request = json.loads((folder / 'collected/c4-v33-dft0-audio/scoring_request.json').read_text())
    return contract, renderer, rendered, request, manifest['kernel_ref']


def prospective_e3():
    _, _, rendered, request, kernel_ref = existing_e2()
    contract, _, renderer, _, _ = sonic_fixture()
    pins = native_latent_pins(renderer)
    rendered.update(latent_source='sonic', checkpoint_step=2000,
        latent_manifest_sha256=contract['latent_result_sha256'],
        latent_contract_sha256=contract['latent_contract_sha256'])
    for row in rendered['rows']:
        row.update(arm='DFT0_SONIC', latent=pins[row['row_id']])
    request['candidate_arms'] = ['DFT0_SONIC']
    request['kernel_sources'].append(renderer['native_inputs']['latent_source']['ref'])
    return contract, renderer, rendered, request, kernel_ref


class Dft0ReceiptControls(unittest.TestCase):
    def test_original_verified_e2_receipts_still_pass(self):
        self.assertEqual(verify_experiment_receipts(*existing_e2()), {})

    def test_prospective_e3_binds_all_28_native_descriptors(self):
        self.assertEqual(len(verify_experiment_receipts(*prospective_e3())), 28)

    def test_e3_rejects_oracle_steps_arm_or_release(self):
        for key, value in [('latent_source', 'oracle'), ('checkpoint_step', 400),
                           ('latent_manifest_sha256', None), ('latent_contract_sha256', '0' * 64)]:
            values = prospective_e3(); values[2][key] = value
            with self.subTest(key=key), self.assertRaises(AssertionError):
                verify_experiment_receipts(*values)
        values = prospective_e3(); values[3]['candidate_arms'] = ['DFT0_ORACLE']
        with self.assertRaises(AssertionError): verify_experiment_receipts(*values)

    def test_e3_rejects_missing_or_changed_latent_mount(self):
        for replacement in (None, 'owner/sc203-unrelated-latents'):
            values = prospective_e3()
            if replacement is None: values[3]['kernel_sources'].pop()
            else: values[3]['kernel_sources'][-1] = replacement
            with self.assertRaises(AssertionError): verify_experiment_receipts(*values)

    def test_e3_rejects_missing_wrong_or_reordered_latents_and_x(self):
        for field in ('missing', 'sha256', 'path', 'bytes', 'shape', 'x', 'order'):
            values = prospective_e3(); row = values[2]['rows'][0]
            if field == 'missing': row['latent'] = None
            elif field == 'x': row['input_x'] = {'path': 'X.flac'}
            elif field == 'order': values[2]['rows'].reverse()
            elif field == 'shape': row['latent']['shape'] = [64, 645]
            elif field == 'bytes': row['latent']['bytes'] += 1
            elif field == 'path': row['latent']['path'] = 'items/wrong/latents.npz'
            else: row['latent']['sha256'] = '0' * 64
            with self.subTest(field=field), self.assertRaises(AssertionError):
                verify_experiment_receipts(*values)

    def test_e2_rejects_sonic_metadata(self):
        values = existing_e2(); values[2]['latent_manifest_sha256'] = '0' * 64
        with self.assertRaises(AssertionError): verify_experiment_receipts(*values)


if __name__ == '__main__':
    unittest.main()
