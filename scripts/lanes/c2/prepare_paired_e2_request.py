"""Bind both completed E2 renders and prepare an unapproved full C3 request."""
import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[3]
SCORER = 'aa1b21ce3106d75e6d771af9cf671dc9d2008ecc'
C2_JOB = 'outputs/lanes/c2/jobs/c2-iad-render-e2-p001-r1'
C4_JOB = 'outputs/lanes/c4/jobs/c4-v33-dft0-render-e2-p001-r1'
C2_REQUEST = 'outputs/lanes/c2/requests/iad_e2_p001_fast_v33.json'
C4_REQUEST = 'outputs/lanes/c4/requests/v33_dft0_render_e2_p001_fast.json'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def prepare(c2_pin, c4_pin):
    assert all(re.fullmatch(r'[0-9a-f]{40}', pin) for pin in (c2_pin, c4_pin))
    bindings = {}

    def read(pin, path):
        raw = subprocess.check_output(['git', 'show', f'{pin}:{path}'], cwd=ROOT)
        bindings[f'{pin}:{path}'] = sha(raw)
        return raw

    def record(pin, path):
        return json.loads(read(pin, path))

    for pin, folder in [(c2_pin, C2_JOB), (c4_pin, C4_JOB)]:
        job = record(pin, folder+'/manifest.json')
        assert job['status'] == 'COMPLETE' and job['private_verified'] and job['version'] == 1
        for ref in [pin, job['submission_commit']]:
            assert sha(read(ref, folder+'/run.py')) == job['script_sha256']
        for output in job['outputs']:
            assert output['path'].startswith(folder+'/collected/')
            assert sha(read(pin, output['path'])) == output['sha256']
        for path, digest in job['source_hashes'].items():
            assert sha(read(job['submission_commit'], path)) == digest

    q2, q4 = record(c2_pin, C2_REQUEST), record(c4_pin, C4_REQUEST)
    m2 = record(c2_pin, C2_JOB+'/collected/iad-render/manifest.json')
    m4 = record(c4_pin, C4_JOB+'/collected/c4-v33-dft0-audio/manifest.json')
    r2 = record(c2_pin, C2_JOB+'/collected/iad-render-runtime/result.json')
    r4 = record(c4_pin, C4_JOB+'/collected/c4-v33-dft0-render/result.json')
    assert r2['status'] == 'COMPLETE_IAD_RENDER' and r2['quality_metrics_computed'] == 0
    assert r4['status'] == 'COMPLETE_C4_DFT0_RENDER' and r4['all_pass']
    assert r4['metric_calls'] == 0 and r4['input_x_to_model'] is False
    contract = r4['render_contract']
    assert contract['no_x'] is True and contract['training_complete'] is True
    assert contract['training_steps'] == 400 and contract['training_sources'] == 64
    assert contract['strengths'] == [1.0]
    assert q2['candidate_arms'] == ['C_ORACLE_ROUNDTRIP', 'IAD_ORACLE_w0250',
                                  'IAD_ORACLE_w0500', 'IAD_ORACLE_w0750', 'IAD_ORACLE_w1000']
    assert q4['candidate_arms'] == ['DFT0_ORACLE']
    for request, manifest, result in [(q2, m2, r2), (q4, m4, r4)]:
        assert request['split'] == manifest['split'] == 'DEV_FIT'
        assert request['gate_eligible'] is False and request['profile'] == 'fast'
        assert request['requested_harness_commit'] == request['scorer_commit'] == SCORER
        assert manifest['status'] == 'COMPLETE' and manifest['checkpoint_step'] == 400
        assert manifest['latent_source'] == 'oracle'
        assert result['manifest_sha256'] == request['renderer_provenance']['manifest_sha256']
        assert manifest['checkpoint_sha256'] == request['renderer_provenance']['checkpoint_sha256']
    keys = ('split_lock_sha256', 'dev_manifest_sha256', 'training_manifest_sha256',
            'training_code_commit', 'pr5_helper_sha256', 'scorer_commit', 'membership_sha256')
    assert all(m2[k] == m4[k] for k in keys)
    # The labels use different commits, but the entire scientific decoder tree is identical.
    science_paths = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only',
        m2['render_code_commit'], '--', 'src/lanes/c2/iad'], cwd=ROOT, text=True).splitlines()
    assert science_paths
    for path in science_paths:
        assert read(m2['render_code_commit'], path) == read(m4['render_code_commit'], path)

    assert len(q2['items']) == len(q4['items']) == 28
    combined = copy.deepcopy(q2)
    combined['candidate_arms'] += q4['candidate_arms']
    combined['kernel_sources'] = sorted(set(q2['kernel_sources']+q4['kernel_sources']))
    combined['dataset_sources'] = sorted(set(q2['dataset_sources']+q4['dataset_sources']))
    for a, b, target in zip(q2['items'], q4['items'], combined['items']):
        assert {k: v for k, v in a.items() if k != 'arms'} == {k: v for k, v in b.items() if k != 'arms'}
        assert a['arms']['C'] == b['arms']['C'] and a['arms']['X'] == b['arms']['X']
        target['arms']['DFT0_ORACLE'] = b['arms']['DFT0_ORACLE']
    geometry = dict(frames=1323000, channels=2, sample_rate=44100, export='FLOAT',
                    score_support=[0, 1320960], starts=[0, 880640],
                    valid_samples=[1320960, 442360], fitted_gain=False, fitted_lag=False)
    for request, manifest, prefix in [(q2, m2, 'iad-render'), (q4, m4, 'c4-v33-dft0-audio')]:
        indexed = {(r['row_id'], r['arm']): r for r in manifest['rows']}
        assert len(indexed) == len(manifest['rows']) == len(request['items'])*len(request['candidate_arms'])
        for item in request['items']:
            for arm in request['candidate_arms']:
                row = indexed[(item['row_id'], arm)]
                pin = item['arms'][arm]
                assert all(row[k] == value for k, value in geometry.items())
                assert row['source_id'] == item['source_id'] and row['split'] == 'DEV_FIT'
                assert pin['path'] == prefix+'/'+row['path']
                assert row['checkpoint_sha256'] == manifest['checkpoint_sha256']
                assert row['input_c']['sha256'] == item['arms']['C']['sha256']
                assert row['input_c']['pcm_float32_sha256'] == item['arms']['C']['pcm_float32_sha256']
                assert all(pin[k] == row[k] for k in ('sha256', 'pcm_float32_sha256'))
                if arm == 'DFT0_ORACLE':
                    assert row['input_x'] is None and row['w'] == 1
    sources = sorted({r['source_id'] for r in combined['items']})
    assert len(sources) == 4
    combined['profile'] = 'full'
    combined['renderer_provenance_by_arm'] = {
        arm: q['renderer_provenance'] for q in [q2, q4] for arm in q['candidate_arms']}
    combined.pop('renderer_provenance')
    combined.pop('source_render_request_sha256')
    combined['paired_request_origins'] = [dict(commit=pin, path=path, sha256=sha(read(pin, path)))
        for pin, path in [(c2_pin, C2_REQUEST), (c4_pin, C4_REQUEST)]]
    combined['submission_authorized'] = False
    combined['scope'] = ('Paired E2 metadata draft: 168 candidate records, 28 pairs, four sources. '
        'C3 must prepare one bounded main-plus-vocal package; no GPU authorization or reservation.')
    membership = {r['row_id']: r for r in map(json.loads,
        read(c2_pin, 'outputs/lanes/c2/DEV_FIT_rows_v33.jsonl').splitlines())}
    validator = {}
    exec(compile(read(SCORER, 'src/lanes/c3/eval/manifest_v33.py'), 'pinned_manifest_v33', 'exec'), validator)
    validator['validate_request'](combined, membership)
    proof = dict(status='VERIFIED_PAIRED_E2_RENDER_METADATA', utc=datetime.now(timezone.utc).isoformat(),
        c2_pin=c2_pin, c4_pin=c4_pin, source_ids=sources, n_sources=4, n_pairs=28,
        c2_waveforms=140, c4_waveforms=28, paired_candidate_records=168,
        same_canonical_order=True, same_reference_file_and_pcm_bindings=True,
        identical_scientific_renderer_files=len(science_paths), c3_validator_pin=SCORER,
        waveform_bytes_verified_locally=False, local_scientific_compute=False,
        quality_scores_available=False, gpu_submission_authorized=False, bindings=bindings)
    return combined, proof


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--c2-pin', required=True)
    parser.add_argument('--c4-pin', required=True)
    parser.add_argument('--request-output', required=True)
    parser.add_argument('--proof-output', required=True)
    args = parser.parse_args()
    request, proof = prepare(args.c2_pin, args.c4_pin)
    request_raw = (json.dumps(request, indent=2)+'\n').encode()
    proof['paired_full_draft_sha256'] = sha(request_raw)
    for name, raw in [(args.request_output, request_raw),
                      (args.proof_output, (json.dumps(proof, indent=2)+'\n').encode())]:
        path = (ROOT/name).resolve()
        assert path.is_relative_to(ROOT/'outputs/lanes/c2')
        with path.open('xb') as stream:
            stream.write(raw)
    print(json.dumps({k: v for k, v in proof.items() if k != 'bindings'}, indent=2))
