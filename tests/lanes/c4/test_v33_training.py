"""Remote-only admission tests protecting the C4 30 GPU-hour allocation."""
from concurrent.futures import ThreadPoolExecutor
import copy
import json
from pathlib import Path
import tempfile
import unittest

from src.lanes.c4.baselines.dft0_command import derive_dft0
from src.lanes.c4.baselines.v33_contract import canonical_hash
from src.lanes.c4.baselines.v33_training import (
    CAPS, PHASE, reserve_training, reserved_totals, session_timeout, validate_training)
from scripts.lanes.c4.guards import science_allowed


def contract():
    options = {
        '--manifest': 'c3/result.json', '--manifest-sha256': 'a'*64,
        '--split-lock-sha256': 'b'*64, '--data-root': 'c3', '--vae-dir': 'vae',
        '--output': 'c2-iad-smoke', '--code-commit': 'c'*40, '--latent-source': 'oracle',
        '--steps': '200', '--frames': '96', '--halo-frames': '16', '--width': '32',
        '--accumulation': '4', '--lr': '0.0001', '--seed': '20333', '--precision': 'fp32',
        '--save-every': '50', '--session-seconds': '3000', '--run-gpu-hours': '10',
        '--require-sources': '8', '--probe-sources': '8'}
    argv = [v for item in options.items() for v in item]
    return dict(schema='sc203-c4-training-v1', study='v33', split='POOL_TRAIN',
                official_split='train', bucket='E2a', allocated_gpus=2,
                c2_commit='c'*40, c3_commit='d'*40, manifest_sha256='a'*64,
                split_lock_sha256='b'*64, mechanics_result_sha256='e'*64,
                c2_ack_message='C2-SYNTHETIC-CONTROL',
                c2_file_hashes={'src/lanes/c2/iad/train.py': 'f'*64},
                iad_argv=argv, dft0_argv=derive_dft0(argv, output='c4-e2a-smoke'),
                server_timeout_s=3600, setup_allowance_s=600)


def job(number=1):
    data = contract()
    return dict(kernel_ref=f'hoangan269/sc203-c4-synthetic-{number}', status='PREPARED',
                new_test_compute=False, script_sha256='9'*64, timeout_s=3600,
                training_contract=data, authority=dict(phase=PHASE, study='v33',
                    split='POOL_TRAIN', official_split='train', arm='DFT0', bucket='E2a',
                    training_contract_sha256=canonical_hash(data)))


def charged(number=1, status='ERROR'):
    data = job(number)
    data.update(status=status, start_utc='synthetic')
    data['training_reservation'] = dict(kernel_ref=data['kernel_ref'], bucket='E2a',
        allocated_gpus=2, server_timeout_s=3600, gpu_hours=2,
        basis='full_requested_session_times_allocated_gpus')
    return data


class TrainingAdmissionControls(unittest.TestCase):
    def test_c2_worker_spec_changes_only_no_x_and_output(self):
        from src.lanes.c4.baselines.v33_dft0_delivery import derive_spec
        value = dict(mode='train', output_name='iad-train', code_commit='c'*40,
            c3_data=dict(split='POOL_TRAIN', result_sha256='a'*64, split_lock_sha256='b'*64),
            runtime={'archive_sha256':'d'*64}, embedded_hashes={'iad/train.py':'e'*64},
            recipe=dict(no_x=False, latent_source='oracle', steps=200, frames=96, halo_frames=16,
                width=32, accumulation=4, lr=1e-4, seed=20333, precision='fp32',
                gradient_checkpointing=True, disable_cudnn=False, save_every=50,
                session_seconds=1620, run_gpu_hours=10, resume=None, resume_sha256=None,
                require_sources=8, probe_sources=8))
        before = copy.deepcopy(value)
        changed = derive_spec(value, 'c4-dft0-smoke')
        self.assertEqual(value, before)
        self.assertTrue(changed['recipe']['no_x'])
        changed['recipe']['no_x'] = False; changed['output_name'] = value['output_name']
        self.assertEqual(changed, value)
        for key, replacement in (('resume','iad.pt'), ('unknown_new_budget',5)):
            altered = copy.deepcopy(value); altered['recipe'][key] = replacement
            with self.assertRaises(ValueError):
                derive_spec(altered, 'c4-dft0-smoke')

    def test_c2_worker_rejects_implicit_booleans_and_nontraining_data(self):
        from src.lanes.c4.baselines.v33_dft0_delivery import argv_from_spec
        from src.lanes.c4.baselines.dft0_command import parse_options
        values = parse_options(contract()['iad_argv'])
        recipe = {k[2:].replace('-','_'):v for k,v in values.items() if k in {
            '--latent-source','--steps','--frames','--halo-frames','--width','--accumulation',
            '--lr','--seed','--precision','--save-every','--session-seconds','--run-gpu-hours',
            '--require-sources','--probe-sources'}}
        recipe.update(no_x=False, gradient_checkpointing=False, disable_cudnn=False,
                      resume=None, resume_sha256=None)
        value = dict(mode='train', output_name='iad-train', code_commit='c'*40,
            c3_data=dict(split='POOL_TRAIN', result_sha256='a'*64, split_lock_sha256='b'*64), recipe=recipe)
        argv_from_spec(value)
        recipe['gradient_checkpointing'] = 'False'
        with self.assertRaises(ValueError):argv_from_spec(value)
        recipe['gradient_checkpointing'] = False
        value['c3_data']['split'] = 'DEV_FIT'
        with self.assertRaises(ValueError):argv_from_spec(value)

    def test_pool_train_and_original_no_x_pair(self):
        self.assertTrue(science_allowed(job()))
        for split in ('DEV_FIT', 'DEV_GATE', 'CONFIRM', 'OFFICIAL', 'EXT', 'test60'):
            value = contract(); value['split'] = split
            with self.assertRaises(ValueError):
                validate_training(value)
        data = contract(); data['dft0_argv'][data['dft0_argv'].index('--lr')+1] = '0.00001'
        with self.assertRaises(ValueError):
            validate_training(data)

    def test_manifest_and_c2_pins_cannot_drift(self):
        for field in ('c2_commit', 'manifest_sha256', 'split_lock_sha256'):
            data = contract(); data[field] = '0'*len(data[field])
            with self.assertRaises(ValueError):
                validate_training(data)
        data = job(); data['training_contract']['bucket'] = 'E3_DFT0_R1'
        with self.assertRaises(ValueError):
            science_allowed(data)

    def test_no_legacy_method_b_reopening(self):
        for phase in ('dev', 'confirm'):
            data = job(); data['authority']['phase'] = phase
            with self.assertRaises(RuntimeError):
                science_allowed(data)

    def test_server_timeout_uses_both_gpus_and_actual_quota(self):
        self.assertEqual(session_timeout(job(), 30), 3600)
        with self.assertRaises(ValueError):
            session_timeout(job(), 0.5)
        for field, value in (('allocated_gpus', 1), ('server_timeout_s', 43200),
                             ('server_timeout_s', 3100), ('setup_allowance_s', 0)):
            data = contract(); data[field] = value
            with self.assertRaises(ValueError):
                validate_training(data)

    def test_failed_ambiguous_and_completed_attempts_keep_full_charge(self):
        data = [charged(i, state) for i, state in enumerate(('ERROR', 'SUBMITTING', 'COMPLETE'))]
        self.assertEqual(reserved_totals(data), {'E2a': 6, 'E3_DFT0_R1': 0})
        data[0]['training_reservation']['gpu_hours'] = 0.001
        with self.assertRaises(ValueError):
            reserved_totals(data)

    def test_attempted_job_without_reservation_and_duplicate_ref_rejected(self):
        data = job(); data['status'] = 'RUNNING'
        with self.assertRaises(ValueError):
            reserved_totals([data])
        with self.assertRaises(ValueError):
            reserved_totals([charged(), charged()])

    def test_cap_and_bucket_are_not_transferable(self):
        self.assertEqual(sum(CAPS.values()), 30)
        with self.assertRaises(ValueError):
            reserved_totals([charged(i) for i in range(6)])
        value = contract(); value['bucket'] = 'round2'
        with self.assertRaises(ValueError):
            validate_training(value)

    def test_reservation_is_persisted_and_cannot_be_reused(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            relative = Path('outputs/lanes/c4/jobs/c4-synthetic/manifest.json')
            path = root/relative; path.parent.mkdir(parents=True)
            data = job(); path.write_text(json.dumps(data))
            self.assertEqual(reserve_training(root, relative, data, 30), 3600)
            saved = json.loads(path.read_text())
            self.assertEqual(saved['status'], 'SUBMITTING')
            self.assertEqual(saved['training_reservation']['gpu_hours'], 2)
            with self.assertRaises(ValueError):
                reserve_training(root, relative, job(), 30)

    def test_simultaneous_accounts_cannot_spend_the_same_remaining_budget(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); jobs = root/'outputs/lanes/c4/jobs'
            jobs.mkdir(parents=True)
            for i in range(4):
                path = jobs/f'c4-used-{i}'/'manifest.json'; path.parent.mkdir()
                path.write_text(json.dumps(charged(i)))
            candidates = []
            for i in (4, 5):
                path = jobs/f'c4-candidate-{i}'/'manifest.json'; path.parent.mkdir()
                value = job(i)
                if i == 5:
                    value['kernel_ref'] = value['kernel_ref'].replace('hoangan269/', 'khanhvyk/')
                path.write_text(json.dumps(value)); candidates.append((path, value))
            def attempt(pair):
                path, value = pair
                try:
                    reserve_training(root, path.relative_to(root), value, 30)
                    return True
                except ValueError:
                    return False
            with ThreadPoolExecutor(max_workers=2) as pool:
                self.assertEqual(sum(pool.map(attempt, candidates)), 1)
            rows = [json.loads(path.read_text()) for path in jobs.glob('*/manifest.json')]
            self.assertEqual(reserved_totals(rows)['E2a'], 10)


if __name__ == '__main__':
    unittest.main()
