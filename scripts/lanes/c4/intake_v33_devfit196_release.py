"""Verify the next canonical DEV_FIT release; do not authorize numerical use."""
from collections import Counter
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess

from guards import ROOT, check_local, c4_guard
from account_pool_c4 import metadata
from kaggle_access import authenticate, output_pages
from intake_v33_dft0_renderer import remote_small
from plan_v33_shards import C3_COMMIT, C3_DIR, EXPECTED
from v33_c3_delivery import PLAN

PIN = '184597a7614d897a0c3338a99d8159ca05630f5f'
RELEASE = 'outputs/lanes/c3/releases/dev_fit_p001_r2_v33.json'
FOLDER = 'outputs/lanes/c3/jobs/c3-v33-latent-fit-p001-r2/'
RESULT_SHA = '77a04d664e7a197912746f371085d331d967cb5a71396f018cc3e398f124f80a'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, name):
    return subprocess.check_output(['git', 'show', pin+':'+name], cwd=ROOT)


def main():
    check_local(ROOT)
    account = 'hoangan269'
    lease = c4_guard(account)
    dest = Path('outputs/lanes/c4/provenance/devfit196_release_intake_v33.json')
    assert not dest.exists(), 'Preserve prior intake'
    release_raw = read(PIN, RELEASE)
    release = json.loads(release_raw)
    assert release['status'] == 'VERIFIED_PRIVATE_RELEASE_METADATA'
    assert release['split'] == 'DEV_FIT' and release['n_items'] == 196
    assert release['canonical_offset'] == 28 and not release['gate_eligible']
    assert not release['training_membership_changes']
    assert not release['private_dataset_transport_complete']
    assert sha(read(PIN, release['proof_path'])) == release['proof_sha256']
    for receipt in release['recipient_readbacks']:
        assert sha(read(PIN, receipt['path'])) == receipt['sha256']
    manifest = json.loads(read(PIN, FOLDER+'manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['private_verified']
    assert manifest['kernel_ref'] == release['kernel_ref']
    assert manifest['version'] == release['version'] == 1
    assert sha(read(manifest['submission_commit'], FOLDER+'run.py')) == manifest['script_sha256']
    for name, digest in manifest['source_hashes'].items():
        assert sha(read(manifest['submission_commit'], name)) == digest
    raw = read(PIN, FOLDER+'collected/'+release['result_path'])
    assert sha(raw) == release['result_sha256'] == RESULT_SHA
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE' and result['n_requested'] == result['n_complete'] == 196
    assert not result['failures'] and not result['remaining_ids'] and result['metrics_computed'] == 0
    assert result['items'] == release['items']
    assert result['runtime']['tf32_matmul'] is True and result['runtime']['tf32_cudnn'] is True
    member_raw = read(C3_COMMIT, C3_DIR+'DEV_FIT_rows.jsonl')
    assert sha(member_raw) == EXPECTED['DEV_FIT_rows.jsonl']
    members = list(map(json.loads, member_raw.splitlines()))
    expected = members[28:224]
    assert [x['row_id'] for x in expected] == [x['row_id'] for x in result['items']]
    assert result['split_lock_sha256'] == release['split_lock_sha256'] == sha(read(C3_COMMIT, C3_DIR+'lock.json'))
    sources = list(dict.fromkeys(x['source_id'] for x in expected))
    assert len(sources) == 28 and set(Counter(x['source_id'] for x in expected).values()) == {7}
    assert not set(sources) & {x['source_id'] for x in members[:28]}
    record_bindings = {}
    expected_files = set()
    for item, member in zip(result['items'], expected):
        relative = 'c3-v33-latents/items/'+item['row_id']+'/record.json'
        record_raw = read(PIN, FOLDER+'collected/'+relative)
        assert sha(record_raw) == item['record_sha256']
        record = json.loads(record_raw)
        assert all(record[k] == v for k, v in member.items())
        assert record['split_lock_sha256'] == result['split_lock_sha256']
        assert record['contract_sha256'] == result['contract_sha256']
        assert record['seed'] == 0 and record['engine'] == 'SM5_PR5_FP32'
        assert record['author_export'] == 'PCM_16' and record['internal_export'] == 'FLOAT'
        assert record['input_frames'] == 1323000 and record['score_support'] == [0, 1320960]
        assert record['latent_shape'] == [2, 64, 645] and record['latent_dtype'] == 'float32'
        assert all(manifest['source_hashes'][k] == v for k, v in record['source_hashes'].items())
        files = {f['name']: f for f in record['files']}
        required = {'C.flac', 'X.flac', 'S.wav', 'S_FLOAT.wav', 'Cv_FLOAT.wav', 'latents.npz'}
        assert required <= set(files) <= required | {'S_author_reference.wav'}
        if 'S_author_reference.wav' in files:
            assert files['S.wav']['sha256'] == files['S_author_reference.wav']['sha256']
        for role in ['C', 'X']:
            assert files[role+'.flac']['sha256'] == record[role+'_flac_sha256']
        expected_files.update(str(Path(relative).parent/f) for f in files)
        expected_files.add(relative)
        record_bindings[relative] = item['record_sha256']
    plan = json.loads(PLAN.read_text())
    candidates = next(x for x in plan['plans'] if x['arm'] == 'BLEND_M1')['shards'][1:8]
    assert [i for s in candidates for i in s['pair_ids']] == [x['row_id'] for x in expected]
    api = authenticate(account)
    observed = metadata(api, 'kernel', release['kernel_ref'])
    assert observed['private'] and observed['version'] == 1
    assert observed['source_sha256'] == manifest['script_sha256']
    assert remote_small(api, observed['ref'], release['result_path'], RESULT_SHA) == raw
    names = [f.file_name for page in output_pages(api, observed['ref']) for f in page.files]
    assert len(names) == len(set(names)) and expected_files <= set(names)
    proof = dict(utc=datetime.now(timezone.utc).isoformat(), c3_commit=PIN,
        release_path=RELEASE, release_sha256=sha(release_raw), result_sha256=RESULT_SHA,
        recipient=account, lease_version=lease['version'], private_source=observed,
        split_lock_sha256=result['split_lock_sha256'], membership_sha256=sha(member_raw),
        canonical_offset=28, n_pairs=196, n_sources=28, source_ids=sources,
        record_bindings=record_bindings, expected_remote_filenames_visible=len(expected_files),
        prior_four_sources_overlap=False,
        next_blend_shards=[dict(index=s['index'], source_ids=s['source_ids'], n_pairs=s['n_pairs']) for s in candidates],
        author_export='PCM_16', internal_export='FLOAT', score_support=[0, 1320960],
        numerical_consumer_verification=False, baseline_inputs_prepared=False,
        consumer_required=['file bytes and decoded PCM', 'S/Cv FLOAT32 PCM hashes and export subtype',
                           'latent tensor shape/dtype/finite values and recorded chunk geometry'],
        local_audio_reads=0, local_tensor_reads=0, model_calls=0, metric_calls=0,
        private_dataset_transport_complete=False, submission_authorized=False,
        scope='Release metadata and remote filename inventory only; C3 consumer receipt required before use')
    dest.write_text(json.dumps(proof, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps(dict(path=str(dest), n_pairs=196, n_sources=28,
        next_blend_shards=[s['index'] for s in candidates], numerical_consumer_verification=False)))


if __name__ == '__main__':
    main()
