"""Serialize final F0 render bindings; no local model, audio, tests or analysis."""
import ast
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    return dict(path=str(path), sha256=sha(path))


def literal_constants(path):
    """Read only literal code constants; never import scientific modules on Mac."""
    known = {}
    class Resolve(ast.NodeTransformer):
        def visit_Name(self, node):
            if node.id in known:
                return ast.parse(repr(known[node.id]), mode='eval').body
            return node
    for node in ast.parse(Path(path).read_text()).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                known[node.targets[0].id] = ast.literal_eval(Resolve().visit(node.value))
            except (ValueError, TypeError):
                pass
    return known


def main():
    arm = sys.argv[1]
    assert arm in ('DFT', 'FGD')
    documents = reenter()
    root = BASE.parent
    dest = root / ('v23/' + arm.lower() + '-final-render-binding-v1')
    assert not dest.exists()
    folder = BASE / (arm.lower() + '-f0-cpu-r1-v22')
    collection_pin = pin(folder / 'summary-collection.json')
    collection = read(collection_pin['path'])
    assert collection['status'] == 'COMPLETE'
    for item in collection['files']:
        assert sha(item['path']) == item['sha256']
    native = read(pin(BASE / 'f0-dev-io-v23/inputs.json')['path'])
    parent = read(pin(BASE / 'f0-dev-io-v23/spec.json')['path'])
    certificate_pin = pin(BASE / 'f0-dev-io-v23/collected-summary/f0-dev-io-profile/result.json')
    certificate = read(certificate_pin['path'])
    assert certificate['source_hashes'] == native['source_hashes'] and certificate['tests'] == 112
    plan_pin = pin(root / 'v22/f0-evaluation-transport-preparation-v1/whole-source-plan.json')
    plan = read(plan_pin['path'])
    result_pin = pin(folder / ('collected-summary/' + arm.lower() + '-f0/result.json'))
    config_pin = pin(folder / ('collected-summary/' + arm.lower() + '-f0/config.json'))
    result, config = read(result_pin['path']), read(config_pin['path'])
    assert result['status'] == 'TRAINED_PENDING_F0_DEV_GATE' and result['fixed_steps_complete']
    assert result['steps'] == config['training']['max_steps'] == 77 and result['t4_count'] == 0
    checkpoint_folder = folder / 'collected-summary' / result['checkpoint']
    receipt_pin = pin(checkpoint_folder / 'receipt.json')
    receipt = read(receipt_pin['path'])
    assert receipt['step'] == result['steps'] and receipt['config_sha256'] == config_pin['sha256']
    checkpoint_pin = dict(path=str(checkpoint_folder / 'adapter.safetensors'), sha256=receipt['adapter_sha256'])
    assert not Path(checkpoint_pin['path']).exists(), 'Adapter stays on Kaggle'
    identity = read(pin(folder / 'submission.json')['path'])
    assert identity['version'] == 1
    owner_ref = identity['ref'].removeprefix('/code/')
    progress('PRE-STEP v23/' + arm + ' final render binding: authority=v23 section 2/W.1/W.6 and 5b; '
             'duplicate check=original complete CPU final checkpoint, existing whole-source plan, absent render owners; '
             'account=lquangnhtt CPU/quota=0 GPU. Serialize 19 immutable source partitions, retaining original '
             '112-test certificate, numerical code and sealed Cv; adapter verification/rendering only on Kaggle.')
    dest.mkdir(parents=True, exist_ok=False)
    package = root / 'v23/native-dev-io-preparation-v1/package'
    files = {name: str(package / name) for name in native['source_hashes']}
    for name, path in files.items():
        assert pin(path)['sha256'] == native['source_hashes'][name]
    worker = dest / 'f0_final_render_worker_v23.py'
    shutil.copyfile('.qa/v21/scripts/f0_final_render_worker_v23.py', worker)
    files[worker.name] = str(worker)
    bindings = dict(arm=arm, training_result=result_pin, training_config=config_pin,
                    checkpoint_receipt=receipt_pin, checkpoint=checkpoint_pin,
                    matched_plans=pin(config['matched_plans']['path']),
                    sigma_receipt=pin(config['sigma_receipt']['path']),
                    phase_r_analysis=pin(config['phase_r_analysis']['path']),
                    phase_r_audit=pin(config['phase_r_audit']['path']), manifest=pin(config['dev_manifest']['path']))
    assert bindings['matched_plans'] == config['matched_plans']
    assert bindings['sigma_receipt'] == config['sigma_receipt']
    fgd = literal_constants(package / 'sonic_panel/fgd_f0_gates.py')['CONTRACT']
    noise = literal_constants(package / 'sonic_panel/fgd_f0_evaluation.py')['NOISE_RECIPE']
    contract = fgd
    if arm == 'DFT':
        contract = {key: fgd[key] for key in ('primary_delta_min', 'primary_ci_low_strictly_greater_than',
                    'visqol_delta_min', 'source_count', 'variants_per_source', 'bootstrap_seed',
                    'bootstrap_resamples', 'bootstrap_unit', 'bootstrap_interval', 'aggregation', 'cv_reference')}
        contract.update(arm='DFT', model_inputs=['z'],
            evaluation_latent='same sample-addressed EC perturbation as the FGD oracle',
            multiplicity='conjunctive F0.1 feasibility; no selection or p-value search',
            f0_2='NOT_APPLICABLE_NO_X', checkpoint_choice='final_training_checkpoint')
    evaluation = dict(arm=arm, contract=contract, noise_recipe=noise,
        checkpoint_choice='final_training_checkpoint', selection=False, fresh_test=False,
        metric_binding=config['metric_binding'])
    for key in ('checkpoint', 'training_result', 'sigma_receipt', 'manifest', 'phase_r_analysis', 'matched_plans'):
        evaluation[key + '_sha256'] = bindings[key]['sha256']
    evaluation_path = dest / 'evaluation.json'
    evaluation_path.write_text(json.dumps(evaluation, indent=2) + '\n')
    bindings['evaluation_spec'] = dict(path=str(evaluation_path), sha256=sha(evaluation_path))
    runtime_path = dest / 'runtime-binding.json'
    runtime_path.write_text(json.dumps(dict(
        status='PASS_SYNTHETIC_DFT_RENDER_SCORE_CONTRACTS' if arm == 'DFT' else 'PASS_SYNTHETIC_F0_RENDER_CONTRACTS',
        source_hashes=certificate['source_hashes'], original_certificate=certificate_pin,
        original_status=certificate['status'], original_tests=certificate['tests'],
        meaning='Compatibility binding of the existing passing 112-test suite; not a new test execution.',
        new_test_execution=False), indent=2) + '\n')
    bindings['runtime_bootstrap'] = dict(path=str(runtime_path), sha256=sha(runtime_path))
    extra = [certificate_pin, native['metadata_certification'], native['lfs_manifest'], plan_pin,
             *[value for value in bindings.values() if isinstance(value, dict) and 'path' in value and value is not checkpoint_pin]]
    for item in extra:
        assert sha(item['path']) == item['sha256']
        files[item['path']] = item['path']
    jobs = []
    registered = read(BASE / 'kaggle-runs.json')['runs']
    for job, group, measured in zip(plan['jobs'], native['groups'], certificate['groups']):
        assert job['index'] == group['index'] == measured['index']
        name = arm.lower() + '-f0-render-' + format(job['index'], '02d') + '-v23'
        assert not (BASE / name).exists() and not any(name in r['ref'] for r in registered)
        envelope = dict(job['envelopes'][arm])
        assert certificate['bootstrap_and_setup_seconds'] + measured['verification_seconds'] < envelope['setup_seconds_bound']
        envelope.update(status='PASS_CPU_DFT_F0_RENDER' if arm == 'DFT' else 'PASS_CPU_F0_RENDER',
            real_mounted_setup_verified=True, original_io_certificate=certificate_pin,
            original_compute_profile=plan['original_profile'],
            interpretation='Original measured setup and conservative prospective full-length CPU bound; not a quality result.')
        envelope_path = dest / ('envelope-' + format(job['index'], '02d') + '.json')
        envelope_path.write_text(json.dumps(envelope, indent=2) + '\n')
        job_files = dict(files, **{str(envelope_path): str(envelope_path)})
        spec = dict(bindings, account=parent['account'], offline_bootstrap=native['offline_bootstrap'],
            source_hashes=native['source_hashes'], original_native_certificate=certificate_pin,
            orchestration_sha256=sha(worker), training_owner_ref=owner_ref,
            model_files=native['model_files'], metadata_certification=native['metadata_certification'],
            lfs_manifest=native['lfs_manifest'], dataset_revision=native['dataset_revision'],
            whole_source_plan=plan_pin, baseline_owners=native['baseline_owners'],
            rows=group['rows'], audio_results=group['audio_results'], generated_results=group['generated_results'],
            partition_index=job['index'], gate_table=config['gate_table'],
            execution=dict(device='cpu', gpu=False, t4_count=0, remote_timeout_seconds=envelope['session_limit_seconds']),
            execution_feasibility=dict(path=str(envelope_path), sha256=sha(envelope_path)))
        refs = {owner_ref} | {v['owner_ref'] for key in ('audio_results', 'generated_results') for v in group[key]}
        entry = ('import time\nsession_started=time.monotonic()\n'
                 'from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\n'
                 'from f0_final_render_worker_v23 import main\nmain(bundle["spec"],session_started)')
        made = pack(name, parent['account'], job_files, entry, spec,
                    timeout=envelope['session_limit_seconds'], datasets=parent['datasets'], kernels=sorted(refs))
        jobs.append(dict(folder=str(made), index=job['index'], account=parent['account'],
                         sources=job['source_ids'], samples=len(group['rows']), spec_sha256=sha(made / 'spec.json')))
    record = dict(status='PREPARED_FIXED_FINAL_F0_RENDER_PARTITIONS', utc=utc(), documents=documents,
                  arm=arm, jobs=jobs, checkpoint=checkpoint_pin, steps=result['steps'], training_device='cpu',
                  original_collection=collection_pin, original_native_certificate=certificate_pin,
                  code_and_gate_unchanged=True, new_tests=0, metrics=0, model_calls=0, gpu_hours=0, new_jobs=0,
                  checkpoint_bytes_verified_on_mac=False, whole_source_plan=plan_pin)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    doc = Path('docs/v23/RECONCILE_v23.md')
    with doc.open('a') as stream:
        stream.write('\n## ' + record['utc'] + ' — ' + arm + ' final evaluation bound\n\n'
            + arm + ' F0 rendering IN PROGRESS (19 partitions prepared, not submitted). Fixed final CPU '
            'checkpoint, original whole-source plan and certified numerical code are bound without local '
            'audio/checkpoint/model work. Runtime compatibility receipts reference the original passing '
            '112-test certificate; no new test run is claimed. Existing Cv seals remain unchanged. '
            'Quality, F1 and F2 remain pending. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
    progress('RESULT v23/' + arm + ' final render: 19 immutable bundles ready; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v23 bind final ' + arm + ' CPU checkpoint to dev rendering',
        'First-submit unique DFT render partitions under available CPU capacity; retain original FGD training '
        'and Pareto collector. Collect final FGD metadata when terminal. No quality gate has passed.',
        [dest, doc, *[j['folder'] for j in jobs]])
    print(json.dumps(dict(status=record['status'], arm=arm, partitions=len(jobs), receipt=str(dest / 'receipt.json'))), flush=True)


if __name__ == '__main__':
    main()
