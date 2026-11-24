"""Verify immutable paired E2 provenance; no local waveform or tensor work."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
C2_JOB = 'outputs/lanes/c2/jobs/c2-iad-e2b-r1'
C4_JOB = 'outputs/lanes/c4/jobs/c4-v33-dft0-e2a-full-r1'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify(c2_pin, c4_pin):
    bindings = {}

    def read(pin, path):
        raw = subprocess.check_output(['git', 'show', f'{pin}:{path}'], cwd=ROOT)
        bindings[f'{pin}:{path}'] = sha(raw)
        return raw

    def read_json(pin, path):
        return json.loads(read(pin, path))

    c2 = read_json(c2_pin, C2_JOB+'/manifest.json')
    c4 = read_json(c4_pin, C4_JOB+'/manifest.json')
    for pin, folder, job in [(c2_pin, C2_JOB, c2), (c4_pin, C4_JOB, c4)]:
        assert job['status'] == 'COMPLETE' and job['private_verified']
        assert sha(read(pin, folder+'/run.py')) == job['script_sha256']
        assert sha(read(job['submission_commit'], folder+'/run.py')) == job['script_sha256']
        for output in job['outputs']:
            assert output['path'].startswith(folder+'/collected/')
            assert sha(read(pin, output['path'])) == output['sha256']
        for path, digest in job['source_hashes'].items():
            assert sha(read(job['submission_commit'], path)) == digest, path

    c2_base = C2_JOB+'/collected/iad-train/'
    c4_base = C4_JOB+'/collected/c4-v33-dft0-e2a-full/'
    r2 = read_json(c2_pin, c2_base+'result.json')
    r4 = read_json(c4_pin, c4_base+'result.json')
    assert r4['training_complete'] and r4['all_pass']
    assert r4['metric_calls'] == 0 and r4['quality_scores_read'] is False
    t4 = r4['train_result']
    for result in [r2, t4]:
        assert result['status'] == 'COMPLETE' and result['step'] == 400
        assert result['sources'] == 64 and result['latent_source'] == 'oracle'
        assert result['scientific_quality_evaluated'] is False
    assert r2['no_x'] is False and t4['no_x'] is True

    recipe2 = read_json(c2_pin, c2_base+'recipe.json')
    recipe4 = read_json(c4_pin, c4_base+'recipe.json')
    assert set(recipe2) == set(recipe4)
    assert {k for k in recipe2 if recipe2[k] != recipe4[k]} == {'no_x', 'architecture'}
    shared = read_json(c2_pin, 'outputs/lanes/c2/shared_e2_recipe_v33.json')
    delivery = read_json(c4_pin, c4['delivery_path'])
    assert delivery['c2_official_recipe_sha256'] == sha(read(c2_pin, 'outputs/lanes/c2/shared_e2_recipe_v33.json'))
    assert delivery['c2_spec']['recipe'] == shared['recipe']
    expected4 = dict(shared['recipe'], no_x=True)
    assert delivery['dft0_spec']['recipe'] == expected4
    for path, digest in r4['training_contract']['c2_file_hashes'].items():
        assert sha(read(shared['code_commit'], path)) == digest
    assert recipe2['architecture']['trainable_parameters'] == 229856
    assert recipe4['architecture']['trainable_parameters'] == 78122626
    assert recipe2['architecture']['decoder_frozen'] is True
    assert recipe4['architecture']['decoder_frozen'] is False
    assert {k for k in recipe2['architecture']
            if recipe2['architecture'][k] != recipe4['architecture'][k]} == {
                'no_x', 'trainable_parameters', 'decoder_frozen'}

    trace2 = [json.loads(row) for row in read(c2_pin, c2_base+'train.jsonl').splitlines()]
    trace4 = [json.loads(row) for row in read(c4_pin, c4_base+'train.jsonl').splitlines()]
    assert len(trace2) == len(trace4) == 400
    for step, (a, b) in enumerate(zip(trace2, trace4), 1):
        assert a['step'] == b['step'] == step
        assert a['samples'] == b['samples'] and len(a['samples']) == 4
    identity_keys = ('source_id', 'variant_id', 'start_sample', 'frames')
    probes = []
    for result in [r2, t4]:
        for phase in ['fixed_probe_before', 'fixed_probe_after']:
            probes.append([{k: row[k] for k in identity_keys} for row in result[phase]['rows']])
    assert len(probes[0]) == 8 and all(rows == probes[0] for rows in probes)
    assert r2['fixed_probe_before'] == t4['fixed_probe_before']

    return dict(status='VERIFIED_PAIRED_E2_METADATA', utc=datetime.now(timezone.utc).isoformat(),
        c2_pin=c2_pin, c4_pin=c4_pin, steps_per_arm=400, train_sources=64,
        paired_training_samples=1600, paired_fixed_probe_windows=8,
        shared_recipe_sha256=delivery['c2_official_recipe_sha256'],
        c2_result_sha256=sha(read(c2_pin, c2_base+'result.json')),
        c4_result_sha256=sha(read(c4_pin, c4_base+'result.json')),
        iad_trainable_parameters=229856, dft0_trainable_parameters=78122626,
        same_order_and_native_crops=True, same_recipe_except_no_x_and_architecture=True,
        scientific_quality_evaluated=False, local_scientific_compute=False,
        checkpoint_bytes_remain_on_kaggle=True,
        scope='Immutable provenance, source hashes, paired source order and crop metadata; not DEV_FIT quality',
        bindings=bindings)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--c2-pin', required=True)
    parser.add_argument('--c4-pin', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    proof = verify(args.c2_pin, args.c4_pin)
    destination = (ROOT/args.output).resolve()
    assert destination.is_relative_to(ROOT/'outputs/lanes/c2')
    destination.write_text(json.dumps(proof, indent=2)+'\n')
    print(json.dumps({k: v for k, v in proof.items() if k != 'bindings'}, indent=2))
