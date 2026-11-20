"""Verify matched E2/E3 render receipts and deliver C3 requests without audio IO."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from verify_job import verify
from package_c4 import unpack
from kaggle_access import authenticate, output_pages
from intake_v33_dft0_renderer import remote_small
from src.lanes.c4.baselines.v33_render_contract import validate_render_contract, validate_render_inputs

C3_PIN = 'aa1b21ce3106d75e6d771af9cf671dc9d2008ecc'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def native_latent_pins(renderer):
    """Reconstruct the pinned C2 loader's descriptors from immutable C3 records."""
    native = renderer['native_inputs']
    folder = 'outputs/lanes/c3/jobs/c3-v33-latent-fit4-r1/collected/'
    pins = {}
    for binding in native['row_bindings']:
        raw = subprocess.check_output(['git', 'show', native['c3_commit'] + ':' + folder + binding['record_path']])
        assert hashlib.sha256(raw).hexdigest() == binding['record_sha256']
        record = json.loads(raw)
        assert record['row_id'] == binding['row_id'] and record['source_id'] == binding['source_id']
        assert record['contract_sha256'] == native['latent_contract_sha256']
        assert record['split_lock_sha256'] == native['split_lock_sha256']
        assert record['split'] == 'DEV_FIT' and record['latent_shape'] == [2, 64, 645]
        entry, = [f for f in record['files'] if f['name'] == 'latents.npz']
        assert entry['sha256'] == binding['latent_sha256']
        assert binding['row_id'] not in pins
        pins[binding['row_id']] = dict(path='items/' + binding['row_id'] + '/latents.npz',
            sha256=entry['sha256'], bytes=entry['bytes'], layout='NCT', shape=[2, 64, 645], hop=2048)
    assert list(pins) == native['row_ids']
    return pins


def verify_experiment_receipts(contract, renderer, rendered, request, kernel_ref):
    """Keep oracle and native-Sonic receipts distinct, including every latent pin."""
    validate_render_contract(contract)
    sonic = contract['latent_source'] == 'sonic'
    assert rendered['latent_source'] == contract['latent_source']
    assert rendered['checkpoint_step'] == contract['training_steps']
    assert rendered['latent_manifest_sha256'] == contract.get('latent_result_sha256')
    assert rendered['latent_contract_sha256'] == contract.get('latent_contract_sha256')
    assert request['candidate_arms'] == [contract['arm']]
    sources = [renderer['dev_source']['ref'], kernel_ref]
    latent_pins = native_latent_pins(renderer) if sonic else {}
    if sonic:
        sources.append(renderer['native_inputs']['latent_source']['ref'])
    assert request['kernel_sources'] == sources
    assert [row['row_id'] for row in rendered['rows']] == contract['row_ids']
    for row in rendered['rows']:
        assert row['arm'] == contract['arm'] and row['w'] == 1 and row['input_x'] is None
        assert row['latent'] == (latent_pins[row['row_id']] if sonic else None)
    return latent_pins


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--request-prefix', required=True)
    args = parser.parse_args()
    assert args.output.parent == Path('outputs/lanes/c4/provenance')
    assert not args.output.exists()
    assert args.request_prefix.startswith('v33_dft0_')
    assert Path(args.request_prefix).name == args.request_prefix
    targets = {profile: Path('outputs/lanes/c4/requests')/(args.request_prefix+'_'+profile+'.json')
               for profile in ('fast', 'full')}
    assert not any(path.exists() for path in targets.values())
    proof = verify(args.folder)
    manifest = json.loads((args.folder/'manifest.json').read_text())
    assert manifest['authority']['phase'] == 'v33-dft0-render'
    result_path = Path(proof['result_path'])
    result = json.loads(result_path.read_text())
    payload = unpack(args.folder/'run.py')
    spec = payload['spec']
    training = json.loads(payload['files'][spec['training_delivery_path']])
    renderer = json.loads(payload['files'][spec['renderer_delivery_path']])
    contract = validate_render_inputs(spec['render_contract'], training, renderer, spec['input_manifest'])
    assert result['render_contract'] == contract == manifest['authority']['render_contract']
    assert result['status'] == 'COMPLETE_C4_DFT0_RENDER' and result['all_pass'] is True
    assert result['n_sources'] == 4 and result['n_rows'] == 28 and result['split'] == 'DEV_FIT'
    assert result['input_x_to_model'] is False and result['quality_scores_read'] is False
    assert result['metric_calls'] == 0 and result['allocated_gpus'] == 2 and result['used_gpus'] == 1
    folder = args.folder/'collected'
    render_path = folder/'c4-v33-dft0-audio/manifest.json'
    request_path = folder/'c4-v33-dft0-audio/scoring_request.json'
    assert sha(render_path) == result['manifest_sha256']
    assert sha(request_path) == result['scoring_request_sha256']
    rendered = json.loads(render_path.read_text())
    request = json.loads(request_path.read_text())
    latent_pins = verify_experiment_receipts(contract, renderer, rendered, request, manifest['kernel_ref'])
    assert rendered['status'] == 'COMPLETE' and rendered['split'] == 'DEV_FIT'
    assert rendered['n_sources'] == 4
    assert rendered['n_requested_rows'] == 28
    for key in ('checkpoint_sha256', 'split_lock_sha256', 'membership_sha256',
                'training_code_commit', 'render_code_commit'):
        assert rendered[key] == contract[key], key
    assert rendered['training_manifest_sha256'] == training['training_contract']['manifest_sha256']
    assert rendered['dev_manifest_sha256'] == contract['dev_result_sha256']
    assert rendered['scorer_commit'] == C3_PIN
    assert rendered['runtime']['tf32_matmul'] is True and rendered['runtime']['tf32_cudnn'] is True
    accelerator = json.loads((folder/'c4-v33-dft0-render/accelerator.json').read_text())
    assert accelerator['cuda_available'] and accelerator['visible_gpu_count'] == 2
    assert len(accelerator['names']) == 2 and all('T4' in name for name in accelerator['names'])
    rows = rendered['rows']
    assert json.loads((folder/'c4-v33-dft0-audio/rows.json').read_text()) == rows
    assert [row['row_id'] for row in rows] == contract['row_ids']
    assert list(dict.fromkeys(row['source_id'] for row in rows)) == contract['source_ids']
    assert request['api'] == 'c3-v33-devfit-v1.1' and request['scorer_commit'] == C3_PIN
    assert request['profile'] == 'fast'
    assert request['gate_eligible'] is False and request['dataset_sources'] == []
    assert request['renderer_provenance']['manifest_sha256'] == sha(render_path)
    membership = {row['row_id']: row for row in map(json.loads,
        payload['files'][spec['membership_path']].splitlines())}
    validator_name = 'src/lanes/c3/eval/manifest_v33.py'
    validator = subprocess.check_output(['git', 'show', C3_PIN+':'+validator_name])
    namespace = {'__name__': 'pinned_c3_metadata', '__file__': validator_name}
    exec(compile(validator, validator_name, 'exec'), namespace)
    namespace['validate_request'](request, membership)
    assert [item['row_id'] for item in request['items']] == contract['row_ids']
    expected_paths = set()
    for row, item, original in zip(rows, request['items'], spec['input_manifest']['rows']):
        assert row['row_id'] == original['pair_id'] and row['source_id'] == original['source_id']
        assert row['frames'] == 1323000 and row['score_support'] == [0, 1320960]
        assert row['sample_rate'] == 44100 and row['channels'] == 2 and row['export'] == 'FLOAT'
        assert row['checkpoint_sha256'] == contract['checkpoint_sha256']
        pin = item['arms'][contract['arm']]
        expected_path = 'c4-v33-dft0-audio/'+row['path']
        assert pin['path'] == expected_path
        assert pin['sha256'] == row['sha256'] and pin['pcm_float32_sha256'] == row['pcm_float32_sha256']
        expected_paths.add(expected_path)
    api = authenticate(manifest['account'])
    for path in (result_path, render_path, request_path):
        relative = path.relative_to(folder).as_posix()
        assert remote_small(api, manifest['kernel_ref'], relative, sha(path)) == path.read_bytes()
    present = {entry.file_name for page in output_pages(api, manifest['kernel_ref']) for entry in page.files}
    assert len(expected_paths) == 28 and expected_paths <= present
    requests = {}
    for profile, path in targets.items():
        value = copy.deepcopy(request)
        value['profile'] = profile
        value['requested_harness_commit'] = C3_PIN
        value['c4_intake'] = dict(origin_request_sha256=sha(request_path),
            kernel_ref=manifest['kernel_ref'], version=manifest['version'], private=True,
            source_sha256=manifest['script_sha256'], result_sha256=proof['result_sha256'],
            transport_changes=['profile', 'requested_harness_commit', 'c4_intake'])
        namespace['validate_request'](value, membership)
        path.write_text(json.dumps(value, indent=2)+'\n')
        requests[profile] = dict(path=str(path), sha256=sha(path), submitted=False)
    proof.update(n_pairs=28, n_sources=4, n_outputs=28, arm=contract['arm'],
        experiment=contract['experiment'],
        checkpoint_sha256=contract['checkpoint_sha256'], checkpoint_step=contract['training_steps'],
        training_sources=contract['training_sources'], latent_source=contract['latent_source'], input_x_to_model=False,
        latent_manifest_sha256=contract.get('latent_result_sha256'),
        latent_contract_sha256=contract.get('latent_contract_sha256'),
        native_input_binding_sha256=contract.get('native_input_binding_sha256'),
        native_latent_bindings_verified=len(latent_pins),
        source_ids=contract['source_ids'], full_frames=1323000, score_support=[0, 1320960],
        allocated_gpus=2, used_gpus=1, wall_s=result['wall_s'], gpu_hours=None,
        remote_waveform_presence_verified=28,
        waveform_hash_scope='Remote pinned renderer checks FLOAT reload and hashes; Mac verifies metadata and presence only',
        requests=requests, c3_validator_sha256=hashlib.sha256(validator).hexdigest(),
        scope=('Practical E3 DFT0 using native Sonic latents; C3 scoring required; no quality claim'
               if contract['latent_source'] == 'sonic' else
               'Full E2 oracle reconstruction; C3 scoring required; no practical E3 or quality claim'))
    args.output.write_text(json.dumps(proof, indent=2)+'\n')
    print(json.dumps({k: proof[k] for k in ('kernel_ref','result_sha256','n_pairs','n_sources','requests')}))


if __name__ == '__main__':
    main()
