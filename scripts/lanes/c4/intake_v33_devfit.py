"""Bind C3's first source-complete DEV_FIT release using metadata only.

Audio, tensors, and numerical scoring stay on Kaggle. C3 consumer receipts
supply observed FLAC subtypes and full decoded PCM hashes before packaging.
"""
import argparse
import ast
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from account_pool_c4 import metadata
from dispatch_io import read_status
from guards import ROOT, check_local
from kaggle_access import authenticate, output_pages
from plan_v33_shards import C3_COMMIT, C3_DIR, EXPECTED
from v33_c3_delivery import PLAN, validate_c3_delivery
from src.lanes.c4.baselines.v33_contract import SM5_COMMIT, validate_fit


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_bytes(commit, path):
    return subprocess.check_output(['git', 'show', commit+':'+str(path)], cwd=ROOT)


def embedded_hashes(source):
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and len(node.value) > 1000:
            try:
                payload = json.loads(zlib.decompress(base64.b64decode(node.value)))
            except (ValueError, zlib.error):
                continue
            if isinstance(payload, dict) and set(payload) == {'files', 'spec'}:
                hashes = {name:sha(body.encode()) for name,body in payload['files'].items()}
                assert hashes == payload['spec']['source_hashes']
                return hashes
    raise ValueError('Expected immutable C3 source payload')


def remote_json(account, ref, name, expected=None):
    import requests
    found = []
    for page in output_pages(authenticate(account), ref):
        for item in page.files:
            if item.file_name != name:
                continue
            try:
                with requests.get(item.url, stream=True, timeout=60) as response:
                    response.raise_for_status()
                    body = bytearray()
                    for chunk in response.iter_content(65536):
                        body.extend(chunk)
                        assert len(body) < 5_000_000, 'Only small JSON metadata'
            except requests.RequestException as error:
                raise RuntimeError('Metadata read failed: '+type(error).__name__) from None
            found.append(bytes(body))
    assert len(found) == 1, 'Expected one small remote JSON result'
    if expected is not None:
        assert found == [expected], 'Remote result differs from immutable C3 release'
    return found[0]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--c3-release-commit', required=True)
    parser.add_argument('--consumer-commit', required=True)
    parser.add_argument('--account', required=True)
    args = parser.parse_args()
    check_local(ROOT)
    for pin in (args.c3_release_commit, args.consumer_commit):
        assert len(pin) == 40
    remote_head = subprocess.check_output(['git', 'ls-remote', 'origin',
        'refs/heads/lane/c3-verify'], text=True).split()[0]
    for pin in (args.c3_release_commit, args.consumer_commit):
        subprocess.run(['git', 'merge-base', '--is-ancestor', pin, remote_head], check=True)
    membership_raw = git_bytes(C3_COMMIT, C3_DIR+'DEV_FIT_rows.jsonl')
    assert sha(membership_raw) == EXPECTED['DEV_FIT_rows.jsonl']
    membership = {r['row_id']: r for r in map(json.loads, membership_raw.splitlines())}
    split_lock = sha(git_bytes(C3_COMMIT, C3_DIR+'lock.json'))
    shard = next(p for p in json.loads(PLAN.read_text())['plans']
                 if p['arm'] == 'BLEND_M1')['shards'][0]
    pair_ids = shard['pair_ids']
    assert len(pair_ids) == 28 and len(shard['source_ids']) == 4
    jobs = {}
    for label, job, commit in (
        ('stage', 'c3-v33-stage-fit4-r1', args.c3_release_commit),
        ('latent', 'c3-v33-latent-fit4-r1', args.c3_release_commit),
        ('consumer', 'c3-v33-reference-check-r1', args.consumer_commit)):
        folder = Path('outputs/lanes/c3/jobs')/job
        manifest = json.loads(git_bytes(commit, folder/'manifest.json'))
        if label != 'consumer':
            assert manifest['status'] == 'COMPLETE' and manifest['private_verified']
        else:
            assert read_status(manifest['account'], manifest['kernel_ref']) == 'COMPLETE'
        recipient = args.account if label != 'consumer' else manifest['account']
        observed = metadata(authenticate(recipient), 'kernel', manifest['kernel_ref'])
        assert observed['private'] and observed['version'] == manifest.get('version', 1)
        assert observed['source_sha256'] == manifest['script_sha256']
        script = git_bytes(commit, folder/'run.py')
        assert sha(script) == observed['source_sha256']
        if label == 'consumer':
            raw = remote_json(recipient, manifest['kernel_ref'], manifest['result_path'])
            hashes = embedded_hashes(script)
            assert json.loads(raw)['source_hashes'] == hashes
            assert all(manifest['source_hashes'].get(k) == v for k,v in hashes.items())
        else:
            raw = git_bytes(commit, folder/'collected'/manifest['result_path'])
            remote_json(recipient, manifest['kernel_ref'], manifest['result_path'], raw)
        jobs[label] = dict(commit=commit, folder=folder, manifest=manifest,
            observed=observed, result=json.loads(raw), result_sha256=sha(raw), raw=raw)
    latent, consumer = jobs['latent']['result'], jobs['consumer']['result']
    assert latent['status'] == 'COMPLETE' and latent['n_complete'] == 28 and not latent['failures']
    assert consumer['status'] in {'PASS', 'DIAGNOSTIC_DRIFT'} and consumer['n_items'] == 28
    assert latent['split_lock_sha256'] == consumer['split_lock_sha256'] == split_lock
    assert consumer['contract_sha256'] == latent['contract_sha256']
    receipts = {r['row_id']: r for r in consumer['receipts']}
    latent_hashes = {r['row_id']: r['record_sha256'] for r in latent['items']}
    assert set(receipts) == set(latent_hashes) == set(pair_ids)
    fit_rows, reference_items = [], []
    for pair in pair_ids:
        original = membership[pair]
        receipt = receipts[pair]
        assert original['split'] == 'DEV_FIT' and original['inner_split'] == 'train'
        for label, field in [('stage', 'reference_record'), ('latent', 'latent_record')]:
            job = jobs[label]
            pin = receipt[field]
            path = Path(pin['path'])
            assert not path.is_absolute() and '..' not in path.parts
            raw = git_bytes(job['commit'], job['folder']/'collected'/path)
            assert sha(raw) == pin['sha256']
            record = json.loads(raw)
            assert all(record[k] == v for k,v in original.items())
            assert record['split_lock_sha256'] == split_lock
            if label == 'latent':
                assert sha(raw) == latent_hashes[pair]
                assert record['input_frames'] == 1323000 and record['seed'] == 0
        arms = {}
        files = {r['name']: r for r in record['files']}
        for arm, filename in [('C', 'C.flac'), ('X', 'X.flac'), ('S', 'S.wav'), ('Cv_FLOAT', 'Cv_FLOAT.wav')]:
            pin = dict(receipt['arms'][arm], sample_rate=44100, channels=2)
            assert pin['sha256'] == files[filename]['sha256']
            assert pin['frames'] == 1323000 and pin['scoring_support'] == [0,1320960]
            assert len(pin['pcm_float32_sha256']) == 64
            arms[arm] = pin
        fit_rows.append(dict(pair_id=pair, source_id=original['source_id'],
            degradations=original['types'], prompt=original['prompt'], seed=0,
            vocal_panel=original['vocal_label']=='vocal',
            inputs={role: arms[source] for role,source in [('X','X'),('S','S'),('V','Cv_FLOAT')]}))
        reference_items.append(dict(original, reference_record=receipt['reference_record'],
            arms={role: arms[role] for role in ('C','X','S')}))
    fit = dict(schema='sc203-c4-fit-input-v1', study='v33', data_owner='C3',
        split='DEV_FIT', official_split='train', c3_contract_sha256=latent['contract_sha256'],
        cohort_sha256=EXPECTED['DEV_FIT.json'], c3_commit=args.c3_release_commit,
        harness_commit='aa1b21ce3106d75e6d771af9cf671dc9d2008ecc', sm5_commit=SM5_COMMIT,
        sm5_precision=dict(dtype='float32', autocast=False, matmul_allow_tf32=True,
            cudnn_allow_tf32=True, c1_ack_message='C1 ACK C4-025 2026-11-20T08:36:25Z',
            c3_ack_message='C3-027/032'),
        waveform=dict(sample_rate=44100, channels=2, frames=1320960, input_frames=1323000,
            export='FLOAT', confirmed_by='C3'), rows=fit_rows)
    validate_fit(fit)
    validate_c3_delivery(fit, 'BLEND_M1', 1)
    base = Path('outputs/lanes/c4/inputs/v33')
    target = base/'devfit_p001.json'
    outputs = [target, base/'devfit_p001_delivery.json', base/'devfit_p001_references.json',
               base/'devfit_p001_consumer_receipt.json']
    assert not any(p.exists() for p in outputs), 'Preserve immutable previous intake'
    fit_raw = (json.dumps(fit, indent=2, allow_nan=False)+'\n').encode()
    kernels = [jobs[label]['observed']['ref'] for label in ('stage','latent')]
    delivery = dict(input_manifest_file_sha256=sha(fit_raw), c3_contract_sha256=fit['c3_contract_sha256'],
        c3_geometry_ack_message='C3-025/027/041; release C3-043',
        c1_split_ack_message='C1 ACK C3-024 2026-11-20T07:57:18Z', waveform_ready=True,
        kernel_sources=kernels, dataset_sources=[],
        kernel_source_pins=[jobs[label]['observed'] for label in ('stage','latent')],
        releases={label:dict(commit=job['commit'], **job['observed'], result_sha256=job['result_sha256'])
            for label,job in jobs.items()},
        consumer_status=consumer['status'], n_prefix_controls=consumer['n_prefix_controls'],
        local_audio_reads=0, local_model_calls=0)
    references = dict(schema='sc203-c4-scoring-references-v1', split='DEV_FIT',
        split_lock_sha256=split_lock, kernel_sources=kernels, dataset_sources=[], items=reference_items)
    target.write_bytes(fit_raw)
    for path, value in zip(outputs[1:], [delivery, references]):
        path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')
    outputs[-1].write_bytes(jobs['consumer']['raw'])
    print(json.dumps(dict(n_sources=4, n_pairs=28, consumer_status=consumer['status'],
        outputs={str(p):sha(p.read_bytes()) for p in outputs}, local_audio_reads=0)))


if __name__ == '__main__':
    main()
