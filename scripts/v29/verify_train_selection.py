"""Verify collected TRAIN selection metadata; never run audio or statistics."""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path[:0] = ['scripts/v25', 'scripts/v24']
from prepare_t0 import unpack


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def committed(path, revision):
    assert subprocess.check_output(['git', 'show', revision + ':' + str(path)]) == Path(path).read_bytes()


def main():
    folder = Path('outputs/v25/jobs/v29-train-selection-r2')
    manifest = read(folder / 'manifest.json')
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc']
    assert manifest['private_verified'] and manifest['new_test_compute'] is False
    committed(folder / 'run.py', manifest['submission_commit'])
    assert sha(folder / 'run.py') == manifest['script_sha256']
    bundle = unpack(folder / 'run.py')
    spec = bundle['spec']
    for name, source in bundle['files'].items():
        assert hashlib.sha256(source.encode()).hexdigest() == manifest['source_hashes'][name]
    for pin in manifest['inputs']:
        assert sha(pin['ref']) == pin['sha256'], pin['ref']
        committed(pin['ref'], manifest['submission_commit'])
    for pin in manifest['outputs']:
        assert sha(pin['path']) == pin['sha256']
    path = folder / 'collected' / manifest['result_path']
    result = read(path)
    assert result['status'] == 'COMPLETE_V29_TRAIN_SELECTION'
    assert result['source_hashes'] == spec['source_hashes'] == manifest['source_hashes']
    train = Path('outputs/v29/cohorts/train24.json')
    test = Path('outputs/v29/cohorts/test60.json')
    assert result['cohort_sha256'] == spec['cohort_sha256'] == sha(train)
    assert result['prereg_sha256'] == spec['prereg_sha256'] == sha('docs/v29/PREREG_LOCALISATION.md')
    assert result['source_ids'] == spec['source_ids'] == read(train)['source_ids']
    assert len(result['source_ids']) == len(set(result['source_ids'])) == result['n_sources'] == 24
    assert not set(result['source_ids']).intersection(read(test)['source_ids'])
    assert result['model_calls'] == result['metric_calls'] == 0
    assert result['new_test_compute'] is False
    assert [r['separator'] for r in result['candidates']] == spec['models']
    screen_hashes = []
    for candidate, pin in zip(result['candidates'], spec['screens']):
        name = candidate['separator']
        proof_path = Path('outputs/v29/provenance') / (name + '_screen_verified.json')
        committed(proof_path, manifest['submission_commit'])
        proof = read(proof_path)
        source_folder = Path('outputs/v25/jobs') / pin['kernel_ref'].split('/sc203-')[1]
        source_manifest = read(source_folder / 'manifest.json')
        source_path = source_folder / 'collected/v29-train-screen/result.json'
        source = read(source_path)
        assert sha(source_path) == pin['result_sha256'] == candidate['result_sha256'] == proof['result_sha256']
        assert source_manifest['status'] == candidate['platform_status'] == pin['platform_status']
        for output in source_manifest['outputs']:
            assert sha(output['path']) == output['sha256']
        assert candidate['screen'] == source['screen']
        assert candidate['source_hashes'] == source['source_hashes']
        assert source['source_ids'] == result['source_ids']
        assert source['new_test_compute'] is False and source['official_split'] == 'train'
        assert source['status'] == candidate['worker_status'] == 'COMPLETE_V29_TRAIN_SCREEN'
        for env_pin in pin['environments']:
            filename = env_pin['filename']
            if 'metadata_result_file' in pin:
                assert name == 'melband_kj' and filename.startswith('melband-environment-')
                assert hashlib.sha256(bundle['files'][filename].encode()).hexdigest() == env_pin['sha256']
                filename = filename.removeprefix('melband-')
            env_path = source_path.parent / filename
            assert sha(env_path) == env_pin['sha256']
            env = read(env_path)
            assert env['settings'] == candidate['settings']
            assert env['source_hashes'] == source['source_hashes']
        settings = candidate['settings']
        assert settings['seed'] == 20261118 and settings['precision'] == 'float32'
        assert settings['batch_size'] == 1 and settings['shifts'] == 0
        assert not settings['tta'] and not settings['tf32'] and not settings['cudnn_benchmark']
        screen_hashes.append(dict(separator=name, result_path=str(source_path),
            result_sha256=sha(source_path), output_hashes=len(source_manifest['outputs'])))
    selected = [r['separator'] for r in result['candidates'] if r['screen']['passed']]
    assert result['selected_models'] == selected == ['melband_kj']
    assert result['selected_n'] == len(selected) == 1
    assert result['same_hardware'] is True
    assert all(r['gpu_names'] == ['Tesla T4'] for r in result['candidates'])
    assert result['calibration'] == {'melband_kj': result['candidates'][2]['screen']['calibration_f_s']}
    assert result['test_launch_allowed'] is False
    assert result['verdict'] == 'SEPARATOR_FLOOR_TOO_HIGH'
    assert result['subreason'] == 'TRAIN_SELECTION_INSUFFICIENT'
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), status='VERIFIED_V29_TRAIN_SELECTION',
        kernel_ref=manifest['kernel_ref'], submission_commit=manifest['submission_commit'],
        result_path=str(path), result_sha256=sha(path), output_hashes=len(manifest['outputs']),
        screens=screen_hashes, cohort_sha256=sha(train), test_cohort_sha256=sha(test),
        prereg_sha256=result['prereg_sha256'], selected_models=selected,
        verdict=result['verdict'], subreason=result['subreason'], test_launch_allowed=False,
        new_test_compute=False, local_metric_calls=0, local_bootstrap_calls=0)
    target = Path('outputs/v29/provenance/train_selection_verified.json')
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    main()
