"""Compare complete paired E3 logs, including exact native-chunk resume chains."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

from intake_c3_fast import read, sha

ROOT = Path(__file__).resolve().parents[3]
COORDINATES = ('source_id', 'variant_id', 'chunk_index', 'start_sample', 'frames')


def compare_traces(left, right, steps, accumulation):
    expected = list(range(1, steps + 1))
    if [row['step'] for row in left] != expected or [row['step'] for row in right] != expected:
        raise ValueError('Missing, duplicated or reordered optimizer step')
    for a, b in zip(left, right):
        if len(a['samples']) != accumulation or len(b['samples']) != accumulation:
            raise ValueError('Microbatch accumulation differs')
        for x, y in zip(a['samples'], b['samples']):
            if any(key not in x or key not in y for key in COORDINATES):
                raise ValueError('Native chunk coordinates must be explicit')
            if x != y:
                raise ValueError('Paired source, variant, native chunk or crop differs')


def verify(c2_pin, c4_pin, c2_jobs, c4_jobs):
    shared_path = 'outputs/lanes/c2/shared_e3_recipe_v33.json'
    shared_raw = read(c2_pin, shared_path)
    shared = json.loads(shared_raw)
    assert shared['phase'] == 'E3-round1' and shared['paired_owner'] == 'C4'
    assert shared['recipe']['steps'] == 2000 and shared['recipe']['require_sources'] == 147
    bindings = {c2_pin + ':' + shared_path: sha(shared_raw)}

    def bound(pin, path):
        raw = read(pin, path)
        bindings[pin + ':' + path] = sha(raw)
        return raw

    def load(pin, path):
        return json.loads(bound(pin, path))

    release_raw = bound(c2_pin, shared['c3_data']['result_path'])
    assert sha(release_raw) == shared['manifest_sha256']
    release = json.loads(release_raw)
    assert release['status'] == 'COMPLETE' and not release['failures']
    membership = {(str(item['source_id']), item['row_id']): item for item in release['items']}
    assert len({source for source, _ in membership}) == 147

    def chain(pin, jobs, no_x):
        trace, recipes, results, checkpoints = [], [], [], []
        previous = previous_ref = None
        for folder in jobs:
            lane = 'c4' if no_x else 'c2'
            assert folder.startswith('outputs/lanes/' + lane + '/jobs/')
            job = load(pin, folder + '/manifest.json')
            assert job['status'] == 'COMPLETE' and job['private_verified'] and job['version'] == 1
            assert sha(bound(pin, folder + '/run.py')) == job['script_sha256']
            assert bound(pin, folder + '/run.py') == bound(job['submission_commit'], folder + '/run.py')
            for path, digest in job['source_hashes'].items():
                assert sha(bound(job['submission_commit'], path)) == digest
            outputs = {entry['path']: entry['sha256'] for entry in job['outputs']}
            base = folder + '/collected/'

            def artifact(relative):
                path = base + relative
                raw = bound(pin, path)
                assert outputs[path] == sha(raw)
                return raw

            outer = json.loads(artifact(job['result_path']))
            result = outer['train_result'] if no_x else outer
            if no_x:
                assert outer['all_pass'] and outer['metric_calls'] == 0
                assert outer['quality_scores_read'] is False
                delivery = load(pin, job['delivery_path'])
                assert outer['training_contract'] == delivery['training_contract']
                assert delivery['intake']['shared_recipe_sha256'] == sha(shared_raw)
                assert delivery['c2_spec']['recipe'] == shared['recipe']
                assert delivery['dft0_spec']['recipe'] == dict(shared['recipe'], no_x=True)
                for path, digest in outer['training_contract']['c2_file_hashes'].items():
                    assert sha(bound(shared['code_commit'], path)) == digest
                resume = outer['resume_plan']
                parent = None if resume is None else dict(
                    kernel_ref=resume['source']['ref'], checkpoint_sha256=resume['checkpoint_sha256'],
                    step=resume['completed_steps'])
                gpu = outer['accelerator']
                assert gpu['cuda_available'] and gpu['visible_gpu_count'] == 2
                assert len(gpu['gpu_names']) == 2 and all('T4' in name for name in gpu['gpu_names'])
            else:
                assert job['code_commit'] == shared['code_commit'] and job['recipe'] == shared['recipe']
                assert job['c3_data'] == shared['c3_data']
                parent = job.get('resume_from')
                gpu = json.loads(artifact('iad-train/gpu_preflight.json'))
                assert gpu['pass'] and gpu['cuda_available'] and gpu['device_count'] == 2
                assert len(gpu['devices']) == 2 and all('T4' in name for name in gpu['devices'])
            if previous is None:
                assert parent is None
                initial_step = 0
            else:
                assert previous['status'] == 'RESUME_REQUIRED'
                assert parent == dict(kernel_ref=previous_ref, checkpoint_sha256=previous['checkpoint_sha256'],
                                      step=previous['step'])
                initial_step = previous['step']
                assert result['fixed_probe_before'] == previous['fixed_probe_before']
            assert result['status'] in ('COMPLETE', 'RESUME_REQUIRED')
            assert result['no_x'] is no_x and result['latent_source'] == 'sonic'
            assert result['sources'] == 147 and result['allocated_gpus'] == 2
            assert result['scientific_quality_evaluated'] is False
            assert len(result['checkpoint_sha256']) == 64
            assert not set(result['checkpoint_sha256']) - set('0123456789abcdef')
            result_dir = str(Path(job['result_path']).parent)
            recipe = json.loads(artifact(result_dir + '/recipe.json'))
            for key, value in dict(shared['recipe'], no_x=no_x).items():
                if key not in ('resume', 'resume_sha256', 'session_seconds'):
                    assert recipe[key] == value
            assert recipe['manifest_sha256'] == shared['manifest_sha256']
            assert recipe['code_commit'] == shared['code_commit']
            assert recipe['split_lock_sha256'] == shared['c3_data']['split_lock_sha256']
            assert result['architecture'] == recipe['architecture']
            rows = [json.loads(line) for line in artifact(result_dir + '/train.jsonl').splitlines() if line]
            assert [row['step'] for row in rows] == list(range(initial_step + 1, result['step'] + 1))
            for row in rows:
                for sample in row['samples']:
                    item = membership[(sample['source_id'], sample['variant_id'])]
                    assert sample['frames'] == shared['recipe']['frames']
                    assert sample['chunk_index'] in (0, 1)
                    assert sample['group'] == '+'.join(item['groups'])
            trace.extend(rows); recipes.append(recipe); results.append(result)
            checkpoints.append(dict(kernel_ref=job['kernel_ref'], step=result['step'], sha256=result['checkpoint_sha256']))
            previous, previous_ref = result, job['kernel_ref']
        assert previous is not None and previous['status'] == 'COMPLETE' and previous['step'] == 2000
        assert all(recipe == recipes[0] for recipe in recipes)
        return trace, recipes[0], results, checkpoints

    left, recipe2, results2, chain2 = chain(c2_pin, c2_jobs, False)
    right, recipe4, results4, chain4 = chain(c4_pin, c4_jobs, True)
    assert set(recipe2) == set(recipe4)
    assert {key for key in recipe2 if recipe2[key] != recipe4[key]} == {'no_x', 'architecture'}
    assert recipe2['architecture']['trainable_parameters'] == 229856
    assert recipe4['architecture']['trainable_parameters'] == 78122626
    assert recipe2['architecture']['encoder_frozen'] and recipe4['architecture']['encoder_frozen']
    assert recipe2['architecture']['decoder_frozen'] and not recipe4['architecture']['decoder_frozen']
    assert {key for key in recipe2['architecture']
            if recipe2['architecture'][key] != recipe4['architecture'][key]} == {
                'no_x', 'trainable_parameters', 'decoder_frozen'}
    compare_traces(left, right, shared['recipe']['steps'], shared['recipe']['accumulation'])
    probes = [[{key: row[key] for key in COORDINATES} for row in result[phase]['rows']]
              for result in [results2[-1], results4[-1]]
              for phase in ['fixed_probe_before', 'fixed_probe_after']]
    assert len(probes[0]) == 8 and all(probe == probes[0] for probe in probes)
    assert results2[-1]['fixed_probe_before'] == results4[-1]['fixed_probe_before']
    return dict(status='VERIFIED_PAIRED_E3_METADATA', utc=datetime.now(timezone.utc).isoformat(),
                c2_pin=c2_pin, c4_pin=c4_pin, shared_recipe_sha256=sha(shared_raw),
                steps_per_arm=2000, train_sources=147, paired_training_samples=8000,
                paired_fixed_probe_windows=8, c2_checkpoint_chain=chain2, c4_checkpoint_chain=chain4,
                iad_trainable_parameters=229856, dft0_trainable_parameters=78122626,
                native_chunk_order_and_crops_match=True, local_scientific_compute=False,
                scope='Complete paired training provenance only; capacity differs; no DEV_FIT efficacy verdict',
                bindings=bindings)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--c2-pin', required=True); parser.add_argument('--c4-pin', required=True)
    parser.add_argument('--c2-job', action='append', required=True)
    parser.add_argument('--c4-job', action='append', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    proof = verify(args.c2_pin, args.c4_pin, args.c2_job, args.c4_job)
    destination = (ROOT / args.output).resolve()
    assert destination.is_relative_to(ROOT / 'outputs/lanes/c2') and not destination.exists()
    destination.write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps({key: value for key, value in proof.items() if key != 'bindings'}, indent=2))
