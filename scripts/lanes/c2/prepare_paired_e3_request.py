"""Join immutable practical E3 renders without loading audio or computing scores."""
import argparse
import copy
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess

from intake_c3_fast import read, sha
from verify_paired_e3 import verify as verify_training

ROOT = Path(__file__).resolve().parents[3]
SCORER = 'aa1b21ce3106d75e6d771af9cf671dc9d2008ecc'
C3_PIN = '76f472851afe396660902e5dc0397a653b55b1af'
LATENT_ROOT = 'outputs/lanes/c3/jobs/c3-v33-latent-fit4-r1/collected/c3-v33-latents'
ARMS = ['IAD_SONIC_w0000', 'IAD_SONIC_w0250', 'IAD_SONIC_w0500',
        'IAD_SONIC_w0750', 'IAD_SONIC_w1000']
GEOMETRY = dict(frames=1323000, channels=2, sample_rate=44100, export='FLOAT',
                score_support=[0, 1320960], starts=[0, 880640],
                valid_samples=[1320960, 442360], fitted_gain=False, fitted_lag=False)


def combine(requests, manifests, training, native, *, profile):
    """Metadata checks protect pair identity, operating points and native latents."""
    assert profile in {'fast', 'full'}
    assert training['status'] == 'VERIFIED_PAIRED_E3_METADATA'
    assert training['steps_per_arm'] == 2000 and training['train_sources'] == 147
    assert training['paired_training_samples'] == 8000
    expected_arms = [ARMS, ['DFT0_SONIC']]
    expected_ids = list(native)
    assert len(expected_ids) == 28 and len({r['source_id'] for r in native.values()}) == 4
    common = ('split_lock_sha256', 'dev_manifest_sha256', 'training_manifest_sha256',
              'training_code_commit', 'pr5_helper_sha256', 'scorer_commit',
              'membership_sha256', 'latent_manifest_sha256', 'latent_contract_sha256')
    assert all(manifests[0][key] == manifests[1][key] for key in common), 'Shared render inputs differ'
    for index, (request, manifest, arms, prefix) in enumerate(zip(
            requests, manifests, expected_arms, ['iad-render', 'c4-v33-dft0-audio'])):
        assert request['candidate_arms'] == arms, 'Practical E3 arm names differ'
        assert request['api'] == 'c3-v33-devfit-v1.1' and request['profile'] == 'fast'
        assert request['split'] == manifest['split'] == 'DEV_FIT' and not request['gate_eligible']
        assert request['scorer_commit'] == manifest['scorer_commit'] == SCORER
        assert request['split_lock_sha256'] == manifest['split_lock_sha256']
        assert manifest['status'] == 'COMPLETE' and manifest['latent_source'] == 'sonic', 'E3 requires Sonic latents'
        assert manifest['checkpoint_step'] == 2000, 'Incomplete E3 checkpoint'
        chain = training['c2_checkpoint_chain' if index == 0 else 'c4_checkpoint_chain']
        assert manifest['checkpoint_sha256'] == chain[-1]['sha256'], 'Render uses a different trained checkpoint'
        provenance = request['renderer_provenance']
        for key in ('checkpoint_sha256', 'training_code_commit', 'render_code_commit',
                    'training_manifest_sha256', 'membership_sha256', 'pr5_helper_sha256'):
            assert provenance[key] == manifest[key], 'Renderer provenance changed: ' + key
        assert [item['row_id'] for item in request['items']] == expected_ids, 'Canonical pair order differs'
        assert manifest['n_sources'] == 4 and manifest['n_requested_rows'] == 28
        assert manifest['runtime']['tf32_matmul'] is True and manifest['runtime']['tf32_cudnn'] is True
        indexed = {(row['row_id'], row['arm']): row for row in manifest['rows']}
        assert len(indexed) == len(manifest['rows']) == 28 * len(arms), 'Missing or duplicate rendered candidate'
        for item in request['items']:
            assert set(item['arms']) == {'C', 'X', *arms}
            original = native[item['row_id']]
            assert item['source_id'] == original['source_id']
            for arm, strength in zip(arms, [0, .25, .5, .75, 1] if index == 0 else [1]):
                row = indexed[(item['row_id'], arm)]
                pin = item['arms'][arm]
                assert row['source_id'] == item['source_id'] and row['split'] == 'DEV_FIT'
                assert row['types'] == item['types'] and row['groups'] == item['groups']
                assert row['w'] == strength and row['checkpoint_sha256'] == manifest['checkpoint_sha256']
                assert all(row[key] == value for key, value in GEOMETRY.items()), 'Native waveform support differs'
                assert pin['path'] == prefix + '/' + row['path']
                assert row['path'] == 'items/' + item['row_id'] + '/' + arm + '.wav'
                assert all(pin[key] == row[key] for key in ('sha256', 'pcm_float32_sha256'))
                assert row['latent'] == original['latent'], 'Native latent identity differs'
                for role, field in [('C', 'input_c'), ('X', 'input_x')]:
                    for key in ('sha256', 'pcm_float32_sha256'):
                        assert item['arms'][role][key] == original[role][key], 'Reference/latent binding differs'
                        if index == 0 or role == 'C':
                            assert row[field][key] == item['arms'][role][key], 'Rendered C/X binding differs'
                if index == 1:
                    assert row['input_x'] is None, 'DFT0 must not consume X'
    q2, q4 = requests
    combined = copy.deepcopy(q2)
    combined['candidate_arms'] += q4['candidate_arms']
    combined['kernel_sources'] = sorted(set(q2['kernel_sources'] + q4['kernel_sources']))
    combined['dataset_sources'] = sorted(set(q2['dataset_sources'] + q4['dataset_sources']))
    for a, b, target in zip(q2['items'], q4['items'], combined['items']):
        assert {k: v for k, v in a.items() if k != 'arms'} == {k: v for k, v in b.items() if k != 'arms'}, 'Paired item metadata differs'
        assert a['arms']['C'] == b['arms']['C'] and a['arms']['X'] == b['arms']['X']
        target['arms']['DFT0_SONIC'] = copy.deepcopy(b['arms']['DFT0_SONIC'])
    combined.update(profile=profile, requested_harness_commit=SCORER, submission_authorized=False,
                    scope='Paired E3 metadata draft; 168 candidates/28 pairs/4 sources; no scoring authorization')
    combined['renderer_provenance_by_arm'] = {
        arm: q['renderer_provenance'] for q in requests for arm in q['candidate_arms']}
    combined.pop('renderer_provenance')
    return combined


def prepare(c2_pin, c4_pin, c2_jobs, c4_jobs, c2_render, c4_render, profile):
    assert all(re.fullmatch(r'[0-9a-f]{40}', pin) for pin in (c2_pin, c4_pin))
    training = verify_training(c2_pin, c4_pin, c2_jobs, c4_jobs)
    bindings = dict(training['bindings'])

    def bound(pin, path):
        raw = read(pin, path)
        bindings[pin + ':' + path] = sha(raw)
        return raw

    def record(pin, path):
        return json.loads(bound(pin, path))

    requests, manifests, origins = [], [], []
    for index, (pin, folder, prefix) in enumerate(zip(
            [c2_pin, c4_pin], [c2_render, c4_render], ['iad-render', 'c4-v33-dft0-audio'])):
        assert folder.startswith('outputs/lanes/' + ('c2' if index == 0 else 'c4') + '/jobs/')
        job = record(pin, folder + '/manifest.json')
        assert job['status'] == 'COMPLETE' and job['private_verified'] and job['version'] == 1
        assert sha(bound(pin, folder + '/run.py')) == job['script_sha256']
        assert bound(pin, folder + '/run.py') == bound(job['submission_commit'], folder + '/run.py')
        for path, digest in job['source_hashes'].items():
            assert sha(bound(job['submission_commit'], path)) == digest
        for output in job['outputs']:
            assert output['path'].startswith(folder + '/collected/')
            assert sha(bound(pin, output['path'])) == output['sha256']
        base = folder + '/collected/'
        result = record(pin, base + job['result_path'])
        manifest_raw = bound(pin, base + prefix + '/manifest.json')
        request_path = base + prefix + '/scoring_request.json'
        request_raw = bound(pin, request_path)
        assert result['manifest_sha256'] == sha(manifest_raw)
        assert result['scoring_request_sha256'] == sha(request_raw)
        request, manifest = json.loads(request_raw), json.loads(manifest_raw)
        assert request['renderer_provenance']['manifest_sha256'] == sha(manifest_raw)
        assert record(pin, base + prefix + '/rows.json') == manifest['rows']
        assert result['n_sources'] == 4 and result['n_rows'] == (140 if index == 0 else 28)
        if index == 0:
            assert result['status'] == 'COMPLETE_IAD_RENDER' and result['quality_metrics_computed'] == 0
            gpu = record(pin, base + 'iad-train/gpu_preflight.json')
            assert gpu['pass'] and gpu['cuda_available'] and gpu['device_count'] == 2
            assert len(gpu['devices']) == 2 and all('T4' in name for name in gpu['devices'])
        else:
            assert result['status'] == 'COMPLETE_C4_DFT0_RENDER' and result['all_pass']
            assert result['metric_calls'] == 0 and result['input_x_to_model'] is False
            contract = result['render_contract']
            assert contract['experiment'] == 'E3-round1' and contract['latent_source'] == 'sonic'
            assert contract['no_x'] and contract['training_complete'] and contract['strengths'] == [1.0]
            assert contract['training_steps'] == 2000 and contract['training_sources'] == 147
            assert contract['checkpoint_sha256'] == manifest['checkpoint_sha256']
            gpu = record(pin, base + 'c4-v33-dft0-render/accelerator.json')
            assert gpu['cuda_available'] and gpu['visible_gpu_count'] == 2
            assert len(gpu['names']) == 2 and all('T4' in name for name in gpu['names'])
        requests.append(request); manifests.append(manifest)
        origins.append(dict(commit=pin, path=request_path, sha256=sha(request_raw)))
    raw = bound(C3_PIN, LATENT_ROOT + '/result.json')
    assert raw == bound(c2_pin, 'outputs/lanes/c2/c3_devfit4_latents_v33.json')
    release = json.loads(raw)
    assert release['status'] == 'COMPLETE' and not release['failures'] and not release['remaining_ids']
    assert manifests[0]['latent_manifest_sha256'] == sha(raw)
    assert manifests[0]['latent_contract_sha256'] == release['contract_sha256']
    native = {}
    for item in release['items']:
        raw = bound(C3_PIN, LATENT_ROOT + '/items/' + item['row_id'] + '/record.json')
        assert sha(raw) == item['record_sha256']
        row = json.loads(raw); files = {entry['name']: entry for entry in row['files']}
        assert row['source_id'] == item['source_id'] and row['split'] == item['split'] == 'DEV_FIT'
        native[item['row_id']] = dict(source_id=item['source_id'],
            latent=dict(path='items/' + item['row_id'] + '/latents.npz', sha256=files['latents.npz']['sha256'],
                        bytes=files['latents.npz']['bytes'], layout='NCT', shape=[2, 64, 645], hop=2048),
            **{role: dict(sha256=files[role + '.flac']['sha256'],
                          pcm_float32_sha256=row[role + '_pcm_float32_sha256']) for role in ('C', 'X')})
    science = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only',
        manifests[0]['render_code_commit'], '--', 'src/lanes/c2/iad'], cwd=ROOT, text=True).splitlines()
    assert science
    for path in science:
        assert bound(manifests[0]['render_code_commit'], path) == bound(manifests[1]['render_code_commit'], path)
    combined = combine(requests, manifests, training, native, profile=profile)
    combined['paired_request_origins'] = origins
    membership = {row['row_id']: row for row in map(json.loads,
        bound(c2_pin, 'outputs/lanes/c2/DEV_FIT_rows_v33.jsonl').splitlines())}
    validator = {}
    exec(compile(bound(SCORER, 'src/lanes/c3/eval/manifest_v33.py'), 'pinned_manifest_v33', 'exec'), validator)
    validator['validate_request'](combined, membership)
    proof = dict(status='VERIFIED_PAIRED_E3_RENDER_METADATA', utc=datetime.now(timezone.utc).isoformat(),
        c2_pin=c2_pin, c4_pin=c4_pin, c3_latent_pin=C3_PIN, profile=profile,
        n_sources=4, n_pairs=28, n_candidate_waveforms=168, native_latent_bindings=28,
        c2_checkpoint_chain=training['c2_checkpoint_chain'], c4_checkpoint_chain=training['c4_checkpoint_chain'],
        paired_training_samples=8000, capacity_matched=False, identical_scientific_renderer_files=len(science),
        c3_validator_pin=SCORER, local_scientific_compute=False, waveform_bytes_verified_locally=False,
        quality_scores_available=False, gpu_submission_authorized=False, bindings=bindings)
    return combined, proof


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for lane in ('c2', 'c4'):
        parser.add_argument('--' + lane + '-pin', required=True)
        parser.add_argument('--' + lane + '-job', action='append', required=True)
        parser.add_argument('--' + lane + '-render', required=True)
    parser.add_argument('--profile', choices=['fast', 'full'], required=True)
    parser.add_argument('--request-output', required=True)
    parser.add_argument('--proof-output', required=True)
    args = parser.parse_args()
    request, proof = prepare(args.c2_pin, args.c4_pin, args.c2_job, args.c4_job,
                             args.c2_render, args.c4_render, args.profile)
    raw = (json.dumps(request, indent=2) + '\n').encode()
    proof['paired_request_sha256'] = sha(raw)
    for name, content in [(args.request_output, raw),
                          (args.proof_output, (json.dumps(proof, indent=2) + '\n').encode())]:
        path = (ROOT / name).resolve()
        assert path.is_relative_to(ROOT / 'outputs/lanes/c2')
        with path.open('xb') as stream:
            stream.write(content)
    print(json.dumps({key: value for key, value in proof.items() if key != 'bindings'}, indent=2))
