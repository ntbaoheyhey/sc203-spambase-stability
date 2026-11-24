"""Bind remote consumer196 to fixed BLEND/M1 shards using metadata only."""
import argparse
import copy
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from guards import ROOT, check_local, c4_guard
from account_pool_c4 import ensure_inputs, metadata
from dispatch_io import read_status
from kaggle_access import authenticate
from intake_v33_devfit import embedded_hashes
from intake_v33_dft0_renderer import remote_small
from plan_v33_shards import C3_COMMIT, C3_DIR, EXPECTED
from v33_c3_delivery import PLAN, validate_c3_delivery
from src.lanes.c4.baselines.v33_contract import validate_fit

RELEASE_PIN = '184597a7614d897a0c3338a99d8159ca05630f5f'
CONSUMER_PIN = '5540148c349f32a6e8c93af0087fcb9392b45cd8'
CONSUMER_SHA = '8efbce891dd413bcc03f3fb25a78cddadccf82efce5d973854ace202b59dd30d'
BASE = Path('outputs/lanes/c4/inputs/v33')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, name):
    return subprocess.check_output(['git', 'show', pin + ':' + name], cwd=ROOT)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--account', required=True)
    args = parser.parse_args()
    check_local(ROOT)
    lease = c4_guard(args.account)
    target = Path('outputs/lanes/c4/provenance/devfit196_consumer_intake_v33.json')
    assert not target.exists(), 'Preserve prior intake'
    destinations = [BASE / f'devfit_p{n:03}{suffix}.json' for n in range(2, 9)
                    for suffix in ['', '_delivery', '_references']]
    assert not any(p.exists() for p in destinations)
    remote = subprocess.check_output(['git', 'ls-remote', 'origin',
        'refs/heads/lane/c3-verify'], text=True).split()[0]
    for pin in [RELEASE_PIN, CONSUMER_PIN]:
        subprocess.run(['git', 'merge-base', '--is-ancestor', pin, remote], check=True)
    prior = json.loads(Path('outputs/lanes/c4/provenance/devfit196_release_intake_v33.json').read_text())
    assert prior['c3_commit'] == RELEASE_PIN and prior['n_pairs'] == 196 and prior['n_sources'] == 28
    release_raw = read(RELEASE_PIN, prior['release_path'])
    assert sha(release_raw) == prior['release_sha256']
    release = json.loads(release_raw)
    latent_folder = 'outputs/lanes/c3/jobs/c3-v33-latent-fit-p001-r2/'
    latent_raw = read(RELEASE_PIN, latent_folder + 'collected/' + release['result_path'])
    assert sha(latent_raw) == release['result_sha256'] == prior['result_sha256']
    latent = json.loads(latent_raw)
    assert latent['items'] == release['items']
    consumer_folder = 'outputs/lanes/c3/jobs/c3-v33-devfit196-consumer-r1/'
    consumer_manifest = json.loads(read(CONSUMER_PIN, consumer_folder + 'manifest.json'))
    consumer_script = read(CONSUMER_PIN, consumer_folder + 'run.py')
    assert sha(consumer_script) == consumer_manifest['script_sha256']
    consumer_raw = (BASE / 'devfit196_consumer_receipt.json').read_bytes()
    assert sha(consumer_raw) == CONSUMER_SHA
    consumer = json.loads(consumer_raw)
    assert consumer['status'] == 'PASS' and not consumer['failures']
    assert consumer['n_items'] == consumer['n_requested'] == 196 and consumer['n_sources'] == 28
    assert consumer['canonical_offset'] == 28 and consumer['gate_eligible'] is False
    assert consumer['model_calls'] == consumer['metric_calls'] == consumer['gpu_calls'] == 0
    assert consumer['waveform_changes'] is False and consumer['local_audio_or_tensor_read'] is False
    assert consumer['source_hashes'] == embedded_hashes(consumer_script)
    for name, digest in consumer['source_hashes'].items():
        assert consumer_manifest['source_hashes'][name] == digest == sha(read(CONSUMER_PIN, name))
    assert consumer['input_result'] == dict(kernel_ref=release['kernel_ref'], path=release['result_path'], sha256=release['result_sha256'])
    ref_path = 'outputs/lanes/c3/releases/dev_fit196_reference_records_v33.json'
    ref_raw = read(CONSUMER_PIN, ref_path)
    references = json.loads(ref_raw)
    assert references['status'] == 'VERIFIED_REFERENCE_RECORD_METADATA'
    assert references['canonical_offset'] == 28 and references['n_items'] == 196 and references['version'] == 1
    stage_folder = 'outputs/lanes/c3/jobs/c3-v33-stage-fit-r3/'
    stage_manifest = json.loads(read(CONSUMER_PIN, stage_folder + 'manifest.json'))
    assert stage_manifest['status'] == 'COMPLETE' and stage_manifest['private_verified']
    stage_raw = read(CONSUMER_PIN, stage_folder + 'collected/' + stage_manifest['result_path'])
    assert sha(stage_raw) == references['result_sha256']
    stage = json.loads(stage_raw)
    assert stage['status'] == 'COMPLETE' and stage['n_complete'] == stage['n_requested'] == 1050 and not stage['failures']
    membership_raw = read(C3_COMMIT, C3_DIR + 'DEV_FIT_rows.jsonl')
    assert sha(membership_raw) == EXPECTED['DEV_FIT_rows.jsonl']
    members = list(map(json.loads, membership_raw.splitlines()))[28:224]
    split_lock = sha(read(C3_COMMIT, C3_DIR + 'lock.json'))
    assert stage['split_lock_sha256'] == references['split_lock_sha256'] == consumer['split_lock_sha256'] == latent['split_lock_sha256'] == split_lock
    assert consumer['contract_sha256'] == latent['contract_sha256']
    expected_ids = [r['row_id'] for r in members]
    assert expected_ids == [r['row_id'] for r in consumer['receipts']] == [r['row_id'] for r in references['items']]
    assert expected_ids == [r['row_id'] for r in latent['items']]
    fit_rows, scoring_rows, record_hashes = {}, {}, {}
    for member, item, receipt, reference in zip(members, latent['items'], consumer['receipts'], references['items']):
        row_id = member['row_id']
        latent_path = 'c3-v33-latents/items/' + row_id + '/record.json'
        record_raw = read(RELEASE_PIN, latent_folder + 'collected/' + latent_path)
        record = json.loads(record_raw)
        assert sha(record_raw) == item['record_sha256'] == receipt['record_sha256'] == prior['record_bindings'][latent_path]
        reference_raw = read(CONSUMER_PIN, reference['reference_record_local'])
        staged_record = json.loads(reference_raw)
        assert sha(reference_raw) == reference['reference_record']['sha256']
        for key, value in member.items():
            assert record[key] == staged_record[key] == value
        assert staged_record['channels'] == 2 and staged_record['frames'] == 1323000
        assert staged_record['score_support'] == [0, 1320960] and staged_record['split_lock_sha256'] == split_lock
        assert {f['name'] for f in staged_record['files']} == {'C.flac', 'X.flac'}
        assert receipt['status'] == 'PASS' and receipt['source_id'] == member['source_id']
        assert receipt['starts'] == record['starts'] == [0, 880640]
        assert receipt['valid_samples'] == record['valid_samples'] == [1320960, 442360]
        assert set(receipt['tensors']) == {'z_hat', 'z_x'}
        for tensor in receipt['tensors'].values():
            assert tensor['shape'] == [2, 64, 645] and tensor['dtype'] == 'float32' and tensor['finite']
            assert len(tensor['sha256_float32']) == 64
        files = {f['name']: f for f in record['files']}
        assert receipt['n_files_verified'] == len(files)
        arm_files = {'C': 'C.flac', 'X': 'X.flac', 'S': 'S.wav', 'S_FLOAT': 'S_FLOAT.wav', 'Cv_FLOAT': 'Cv_FLOAT.wav'}
        if 'S_author_reference.wav' in files:
            arm_files['S_AUTHOR_REFERENCE'] = 'S_author_reference.wav'
        assert set(receipt['arms']) == set(arm_files)
        for arm, filename in arm_files.items():
            audio = receipt['arms'][arm]
            assert audio['path'] == 'c3-v33-latents/items/' + row_id + '/' + filename
            assert audio['sha256'] == files[filename]['sha256']
            assert audio['sample_rate'] == 44100 and audio['channels'] == 2 and audio['frames'] == 1323000
            assert audio['scoring_support'] == [0, 1320960] and len(audio['pcm_float32_sha256']) == 64
            assert audio['subtype'] == ('FLOAT' if arm in ['S_FLOAT', 'Cv_FLOAT'] else 'PCM_16')
        for arm in ['C', 'X']:
            audio = receipt['arms'][arm]
            assert audio['sha256'] == record[arm + '_flac_sha256'] == staged_record[arm + '_flac_sha256'] == reference[arm + '_file_sha256']
            assert audio['pcm_float32_sha256'] == record[arm + '_pcm_float32_sha256'] == staged_record[arm + '_pcm_float32_sha256'] == reference[arm + '_pcm_float32_sha256']
        fit_rows[row_id] = dict(pair_id=row_id, source_id=member['source_id'], degradations=member['types'],
            prompt=member['prompt'], seed=0, vocal_panel=member['vocal_label'] == 'vocal',
            inputs={role: receipt['arms'][arm] for role, arm in [('X', 'X'), ('S', 'S'), ('V', 'Cv_FLOAT')]})
        scoring_rows[row_id] = dict(member, reference_record=reference['reference_record'],
            arms={arm: receipt['arms'][arm] for arm in ['C', 'X', 'S']})
        record_hashes[row_id] = dict(latent=sha(record_raw), staged_reference=sha(reference_raw))
    # Each authentication switch is sequential, in this isolated process.
    ref = consumer_manifest['kernel_ref']
    assert read_status('cementtttt', ref) == 'COMPLETE'
    source = metadata(authenticate('cementtttt'), 'kernel', ref)
    assert source['private'] and source['version'] == 1 and source['source_sha256'] == consumer_manifest['script_sha256']
    assert remote_small(authenticate('cementtttt'), ref, consumer_manifest['result_path'], CONSUMER_SHA) == consumer_raw
    kernels = [references['kernel_ref'], release['kernel_ref']]
    access = ensure_inputs(args.account, kernels=kernels)
    for observed, manifest, source_pin, result_raw in [
        (access[0], stage_manifest, CONSUMER_PIN, stage_raw),
        (access[1], json.loads(read(RELEASE_PIN, latent_folder + 'manifest.json')), RELEASE_PIN, latent_raw)]:
        assert observed['version'] == manifest['version'] == 1 and observed['private']
        assert observed['source_sha256'] == manifest['script_sha256']
        assert remote_small(authenticate(args.account), observed['ref'], manifest['result_path'], sha(result_raw)) == result_raw
    template = json.loads((BASE / 'devfit_p001.json').read_text())
    template.update(c3_commit=RELEASE_PIN, c3_contract_sha256=latent['contract_sha256'])
    plan = json.loads(PLAN.read_text())
    shards = next(p for p in plan['plans'] if p['arm'] == 'BLEND_M1')['shards'][1:8]
    assert [p for shard in shards for p in shard['pair_ids']] == expected_ids
    files_written = {}
    for shard in shards:
        index = shard['index']
        fit = copy.deepcopy(template)
        fit['rows'] = [fit_rows[row_id] for row_id in shard['pair_ids']]
        validate_fit(fit); validate_c3_delivery(fit, 'BLEND_M1', index)
        fit_raw = (json.dumps(fit, indent=2, allow_nan=False) + '\n').encode()
        delivery = dict(input_manifest_file_sha256=sha(fit_raw), c3_contract_sha256=fit['c3_contract_sha256'],
            c3_geometry_ack_message='C3-070/075 immutable DEV_FIT196 and consumer; canonical native geometry',
            c1_split_ack_message='C1 ACK C3-024 2026-11-20T07:57:18Z', waveform_ready=True,
            kernel_sources=kernels, dataset_sources=[], kernel_source_pins=access,
            latent_release_commit=RELEASE_PIN, reference_release_commit=CONSUMER_PIN,
            consumer_source_commit=CONSUMER_PIN, consumer_private_source=source,
            consumer_result_sha256=CONSUMER_SHA, consumer_status='PASS',
            consumer_receipt_path=str(BASE / 'devfit196_consumer_receipt.json'),
            immutable_reference_release_sha256=sha(ref_raw), local_audio_reads=0, local_model_calls=0)
        refs = dict(schema='sc203-c4-scoring-references-v1', split='DEV_FIT', split_lock_sha256=split_lock,
            kernel_sources=kernels, dataset_sources=[], items=[scoring_rows[p] for p in shard['pair_ids']])
        for suffix, raw in [('', fit_raw), ('_delivery', (json.dumps(delivery, indent=2) + '\n').encode()),
                            ('_references', (json.dumps(refs, indent=2) + '\n').encode())]:
            path = BASE / f'devfit_p{index:03}{suffix}.json'
            path.write_bytes(raw); files_written[str(path)] = sha(raw)
    proof = dict(utc=datetime.now(timezone.utc).isoformat(), release_commit=RELEASE_PIN,
        consumer_source_commit=CONSUMER_PIN, consumer_private_source=source, consumer_result_sha256=CONSUMER_SHA,
        consumer_source_was_prepared_at_pin=True, live_consumer_status='COMPLETE',
        reference_release_path=ref_path, reference_release_sha256=sha(ref_raw), reference_release_commit=CONSUMER_PIN,
        private_input_access=access, recipient=args.account, lease_version=lease['version'],
        n_pairs=196, n_sources=28, source_ids=prior['source_ids'], canonical_offset=28,
        record_bindings=record_hashes, output_files=files_written, shard_indices=list(range(2, 9)),
        file_pcm_tensor_receipts_verified=True, transforms_changed=False, source_selection_performed=False,
        local_audio_reads=0, local_tensor_reads=0, local_model_calls=0, local_metric_calls=0,
        private_dataset_transport_complete=False, baseline_save_performed=False)
    target.write_text(json.dumps(proof, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(dict(proof=str(target), pairs=196, sources=28, shards=list(range(2, 9)), files=len(files_written))))


if __name__ == '__main__':
    main()
