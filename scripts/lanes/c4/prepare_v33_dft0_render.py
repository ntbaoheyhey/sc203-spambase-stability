"""Package a complete, immutable matched DFT0 checkpoint for C3 DEV_FIT."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from guards import check_local, job_folder, ROOT
from package_c4 import package, sha
from src.lanes.c4.baselines.v33_contract import canonical_hash
from src.lanes.c4.baselines.v33_dft0_delivery import validate_delivery
from src.lanes.c4.baselines.v33_render_contract import validate_render_inputs, experiment_settings


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--training-job', type=Path, required=True)
    parser.add_argument('--guard-proof', type=Path, required=True)
    parser.add_argument('--account', required=True)
    parser.add_argument('--attempt', type=int, default=1)
    parser.add_argument('--experiment', choices=['full-E2', 'E3-round1'], default='full-E2')
    args = parser.parse_args()
    check_local(ROOT)
    folder = job_folder(ROOT, args.training_job)
    parent_path = folder/'manifest.json'; parent = json.loads(parent_path.read_text())
    result_path = folder/'collected'/parent['result_path']; result = json.loads(result_path.read_text())
    parent_proof_path = Path('outputs/lanes/c4/provenance')/(folder.name+'_verified.json')
    parent_proof = json.loads(parent_proof_path.read_text())
    assert parent['status'] == 'COMPLETE' and parent['private_verified']
    assert parent_proof['all_pass'] and parent_proof['private_verified']
    assert parent_proof['result_sha256'] == sha(result_path)
    assert parent_proof['version'] == parent['version'] and parent_proof['script_sha256'] == parent['script_sha256']
    assert result['all_pass'] and result['training_complete']
    child = result['train_result']; assert child['status'] == 'COMPLETE' and child['no_x'] is True
    base = Path('outputs/lanes/c4/inputs/v33')
    sonic = args.experiment == 'E3-round1'
    latent, arm, steps, sources, code = experiment_settings(args.experiment)
    training_path = base/('dft0_e3_delivery.json' if sonic else 'dft0_full_e2_delivery.json')
    training = validate_delivery(json.loads(training_path.read_text()))
    renderer_path = base/('dft0_e3_renderer_delivery.json' if sonic else 'dft0_renderer_delivery.json')
    renderer = json.loads(renderer_path.read_text())
    fit_path = base/'devfit_p001.json'; fit = json.loads(fit_path.read_text())
    recipe_path = result_path.with_name('recipe.json'); recipe = json.loads(recipe_path.read_text())
    assert any(p['path'] == str(recipe_path) and p['sha256'] == sha(recipe_path) for p in parent['outputs'])
    assert recipe['manifest_sha256'] == training['training_contract']['manifest_sha256']
    assert recipe['code_commit'] == training['c2_spec']['code_commit']
    assert child['step'] == steps and child['sources'] == sources and child['latent_source'] == latent
    assert recipe['code_commit'] == code
    for key, value in training['dft0_spec']['recipe'].items():
        if key not in {'resume', 'resume_sha256', 'session_seconds'}:
            assert recipe[key] == value, 'Trained recipe changed: '+key
    contract = dict(schema='sc203-c4-dft0-render-v1', experiment=args.experiment, latent_source=latent,
        arm=arm, split='DEV_FIT', official_split='train', gate_eligible=False,
        training_complete=True, parent_private=True, no_x=True,
        training_steps=child['step'], training_sources=child['sources'], strengths=[1.0], input_x_to_model=False,
        parent_ref=parent['kernel_ref'], parent_version=parent['version'],
        parent_source_sha256=parent['script_sha256'], parent_result_sha256=sha(result_path),
        parent_recipe_sha256=sha(recipe_path), checkpoint_sha256=child['checkpoint_sha256'],
        training_code_commit=recipe['code_commit'], render_code_commit=renderer['c2_code_commit'],
        training_contract_sha256=canonical_hash(training['training_contract']),
        dev_result_sha256=renderer['dev_result_sha256'], membership_sha256=renderer['membership_sha256'],
        split_lock_sha256=renderer['split_lock_sha256'], input_manifest_sha256=canonical_hash(fit),
        row_start=0, row_count=28, row_ids=renderer['row_ids'], source_ids=renderer['source_ids'],
        full_frames=1323000, score_support=[0, 1320960])
    if sonic:
        native = renderer['native_inputs']
        contract.update(latent_result_sha256=native['latent_result_sha256'],
            latent_contract_sha256=native['latent_contract_sha256'],
            native_input_binding_sha256=canonical_hash(native))
    validate_render_inputs(contract, training, renderer, fit)
    assert args.guard_proof.parent == Path('outputs/lanes/c4/provenance')
    guard = json.loads(args.guard_proof.read_text())
    assert guard['all_pass'] and guard['private_verified'] and guard['phase'] == 'guard-test'
    scripts = Path('scripts/lanes/c4'); modules = Path('src/lanes/c4/baselines')
    checked = [scripts/'guards.py', scripts/'job_c4.py', scripts/'v33_dft0_render_worker.py',
               modules/'v33_render_contract.py', Path('tests/lanes/c4/test_v33_render.py')]
    for path in checked:
        assert guard['source_hashes'][str(path)] == sha(path), 'Render controls are stale'
    membership = base/'devfit_membership.jsonl'
    paths = [modules/name for name in ('v33_contract.py','v33_precision.py','v33_training.py',
                                      'v33_dft0_delivery.py','v33_e3_delivery.py','dft0_command.py','v33_render_contract.py')]
    paths += [scripts/'v33_dft0_render_worker.py', scripts/'v33_dft0_full_worker.py',
              training_path, renderer_path, membership]
    inputs = [*paths, *checked, args.guard_proof, parent_path, result_path, recipe_path, parent_proof_path,
              fit_path, scripts/'prepare_v33_dft0_render.py', scripts/'package_c4.py',
              Path('docs/lanes/c4/learn/dft0_render.md')]
    kernels = list(dict.fromkeys([*training['kernel_sources'], renderer['dev_source']['ref'], parent['kernel_ref']]))
    pins = [*training['kernel_source_pins'], renderer['dev_source'],
            dict(ref=parent['kernel_ref'], version=parent['version'], private=True, source_sha256=parent['script_sha256'])]
    if sonic:
        native_source = renderer['native_inputs']['latent_source']
        kernels = list(dict.fromkeys([*kernels, native_source['ref']]))
        pins.append(native_source)
    stage = 'e3' if sonic else 'e2'
    output = package(f'c4-v33-dft0-render-{stage}-p001-r{args.attempt}', args.account,
        {str(p): p.read_text() for p in paths},
        dict(training_delivery_path=str(training_path), renderer_delivery_path=str(renderer_path),
             membership_path=str(membership), input_manifest=fit, render_contract=contract), inputs,
        phase='v33-dft0-render', result_root='c4-v33-dft0-render', entrypoint='v33_dft0_render_worker',
        kernels=kernels, datasets=training['dataset_sources'], gpu=True, internet=True,
        authority=dict(phase='v33-dft0-render', study='v33', split='DEV_FIT', official_split='train',
                       arm=arm, render_contract=contract, render_contract_sha256=canonical_hash(contract)))
    path = output/'manifest.json'; record = json.loads(path.read_text())
    record['timeout_s'] = 1800
    record['collect_roots'] = ['c4-v33-dft0-render', 'c4-v33-dft0-audio', 'runtime-lock.json']
    record['kernel_source_pins'] = pins
    record['render_guard_proof'] = dict(path=str(args.guard_proof), sha256=sha(args.guard_proof))
    record['collect_paths'] = ['c4-v33-dft0-render/'+name for name in ['result.json','accelerator.json','runtime.json']]
    record['collect_paths'] += ['c4-v33-dft0-audio/'+name for name in ['manifest.json','rows.json','scoring_request.json']]
    path.write_text(json.dumps(record, indent=2)+'\n')


if __name__ == '__main__':
    main()
