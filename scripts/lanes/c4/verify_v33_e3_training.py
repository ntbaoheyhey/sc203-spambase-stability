"""Verify a first-session E3 DFT0 checkpoint through metadata only."""
import argparse
import ast
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from guards import ROOT, check_local
from verify_job import verify
from kaggle_access import authenticate, output_pages
from dispatch_io import read_status
from intake_v33_dft0_renderer import remote_small
from src.lanes.c4.baselines.v33_e3_delivery import validate_e3_delivery

C2_METADATA_PIN = 'cbfc8625cf29ee769a62068306e180639d9700d1'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, name):
    return subprocess.check_output(['git', 'show', pin + ':' + name], cwd=ROOT)


def training_validator():
    name = 'scripts/lanes/c2/verify_iad_training.py'
    raw = read(C2_METADATA_PIN, name)
    nodes = [n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef)
             and n.name in {'finite', 'verify_records'}]
    assert {n.name for n in nodes} == {'finite', 'verify_records'}
    namespace = {'math': math}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), name, 'exec'), namespace)
    return namespace['verify_records'], sha(raw)


def native_coordinates(delivery, history, before, after):
    """Check source and native support bounds without reading a waveform or tensor."""
    selected = json.loads(delivery['intake']['c2_files']['C3_TRAIN_manifest.json'])
    data = delivery['c2_spec']['c3_data']
    records = {}
    for item in selected['items']:
        name = ('outputs/lanes/c3/jobs/c3-v33-latent-train-p000-r1/collected/'
                'c3-v33-latents/items/' + item['row_id'] + '/record.json')
        raw = read(data['c3_release_commit'], name)
        assert sha(raw) == item['record_sha256']
        row = json.loads(raw)
        assert row['row_id'] == item['row_id'] and row['source_id'] == item['source_id']
        assert row['split'] == 'POOL_TRAIN' and row['inner_split'] == 'train'
        assert row['contract_sha256'] == data['contract_sha256'] and row['split_lock_sha256'] == data['split_lock_sha256']
        assert row['latent_shape'] == [2, 64, 645] and row['score_support'] == [0, 1320960]
        records[(str(row['source_id']), row['row_id'])] = row
    assert len(records) == len(selected['items']) == 147
    coordinates = [sample for step in history for sample in step['samples']]
    probes = before['rows'] + (after['rows'] if after is not None else [])
    for sample in coordinates + probes:
        key = str(sample['source_id']), sample['variant_id']
        assert key in records, 'Coordinate outside the frozen TRAIN147 release'
        record = records[key]
        chunk, start, frames = sample['chunk_index'], sample['start_sample'], sample['frames']
        assert type(chunk) is int and chunk in (0, 1)
        assert type(start) is int and frames == delivery['dft0_spec']['recipe']['frames'] == 96
        offset = start - record['starts'][chunk]
        assert offset >= 0 and offset % 2048 == 0
        end = start + frames * 2048
        assert end <= min(record['starts'][chunk] + record['valid_samples'][chunk], record['score_support'][1]), 'Crop exceeds native valid/scoring support'
        if 'group' in sample:
            assert sample['group'] == '+'.join(record['groups'])
    return dict(record_hashes_verified=147, training_coordinates=len(coordinates),
                fixed_probe_coordinates=len(probes), all_native_chunk_windows_in_support=True,
                c3_record_pin=data['c3_release_commit'])


def main(args):
    check_local(ROOT)
    assert args.output.parent == Path('outputs/lanes/c4/provenance') and not args.output.exists()
    manifest = json.loads((args.folder / 'manifest.json').read_text())
    assert read_status(manifest['account'], manifest['kernel_ref']) == 'COMPLETE'
    generic = verify(args.folder)
    delivery = validate_e3_delivery(json.loads(Path(manifest['delivery_path']).read_text()))
    root = args.folder / 'collected'
    result_path = root / manifest['result_path']; result = json.loads(result_path.read_text())
    directory = result_path.parent
    assert result['training_contract'] == manifest['training_contract'] == delivery['training_contract']
    assert result['resume_plan'] is None, 'Use an explicit chained verifier for resumed sessions'
    child = result['train_result']
    assert result['training_complete'] is (child['status'] == 'COMPLETE')
    assert child['no_x'] is True and child['latent_source'] == 'sonic' and child['sources'] == 147
    assert result['metric_calls'] == 0 and result['quality_scores_read'] is False and child['scientific_quality_evaluated'] is False
    loads = lambda name: json.loads((directory / name).read_text())
    assert child == loads('c2-worker-result.json')
    accelerator, recipe, before = loads('accelerator.json'), loads('recipe.json'), loads('probe_before.json')
    after = loads('probe_after.json') if (directory / 'probe_after.json').exists() else None
    assert accelerator == result['accelerator']
    assert recipe['architecture'] == child['architecture']
    assert recipe['architecture']['trainable_parameters'] == 78122626
    assert recipe['architecture']['encoder_frozen'] is True and recipe['architecture']['decoder_frozen'] is False
    for key, value in delivery['dft0_spec']['recipe'].items():
        if key not in {'resume', 'resume_sha256', 'session_seconds'}:
            assert recipe[key] == value, key
    assert recipe['manifest_sha256'] == delivery['training_contract']['manifest_sha256']
    assert recipe['split_lock_sha256'] == delivery['training_contract']['split_lock_sha256']
    assert recipe['code_commit'] == delivery['c2_spec']['code_commit']
    history = [json.loads(line) for line in (directory / 'train.jsonl').read_text().splitlines() if line]
    checker, checker_sha = training_validator()
    gpu = dict(pass_=accelerator['cuda_available'], device_count=accelerator['visible_gpu_count'],
               cuda_available=accelerator['cuda_available'], devices=accelerator['gpu_names'])
    gpu['pass'] = gpu.pop('pass_')
    checked = checker(delivery['dft0_spec']['recipe'], child, gpu, history, before, after, initial_step=0)
    coordinates = native_coordinates(delivery, history, before, after)
    mechanics = loads('mechanics.json')
    assert mechanics['all_pass'] is True and mechanics['native_tests']
    assert all(row.get('pass', row.get('pass_', False)) for row in mechanics['native_tests'])
    assert manifest['training_reservation']['gpu_hours'] == result['charged_reserved_gpu_hours'] == 8
    api = authenticate(manifest['account'])
    paths = [result_path] + [directory / name for name in ['c2-worker-result.json', 'accelerator.json',
        'recipe.json', 'train.jsonl', 'probe_before.json', 'mechanics.json']]
    if after is not None:
        paths.append(directory / 'probe_after.json')
    for path in paths:
        raw = path.read_bytes()
        assert remote_small(api, manifest['kernel_ref'], path.relative_to(root).as_posix(), sha(raw)) == raw
    checkpoint = delivery['dft0_spec']['output_name'] + '/latest.pt'
    present = [entry.file_name for page in output_pages(api, manifest['kernel_ref'])
               for entry in page.files if entry.file_name == checkpoint]
    assert present == [checkpoint]
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), status='VERIFIED_DFT0_E3_SESSION_METADATA',
        kernel_ref=manifest['kernel_ref'], version=manifest['version'], submission_commit=manifest['submission_commit'],
        result_sha256=generic['result_sha256'], c2_metadata_pin=C2_METADATA_PIN, validator_sha256=checker_sha,
        **checked, **coordinates, training_sources=147, native_sonic=True, no_x=True,
        actual_gpus=accelerator['gpu_names'], reserved_gpu_hours=8, checkpoint_present_remote=True,
        checkpoint_downloaded=False, checkpoint_hash_scope='Immutable wrapper hash; tensor readback remains remote',
        all_metadata_bytes_independently_read=True, local_audio_reads=0, local_tensor_reads=0,
        local_scientific_execution=False, paired_iad_comparison_performed=False)
    args.output.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    main(parser.parse_args())
