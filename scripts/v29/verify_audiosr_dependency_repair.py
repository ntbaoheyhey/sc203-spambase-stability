"""Check CPU remedy receipts and inventory; never import AudioSR locally."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

sys.path[:0] = ['scripts/v25', 'scripts/v24']
from prepare_t0 import unpack
from verify_audiosr_environment import read, sha


def main():
    folder = Path('outputs/v25/jobs/v26-generality-audiosr-env-r2')
    m = read(folder / 'manifest.json'); meta = read(folder / 'kernel-metadata.json')
    assert m['status'] == 'COMPLETE' and m['end_utc'] and m['private_verified']
    assert meta['is_private'] and not meta['enable_gpu']
    assert meta['kernel_sources'] == ['mnhcutephoomaique/sc203-v26-generality-audiosr-env-r1']
    assert sha(folder / 'run.py') == m['script_sha256']
    assert hashlib.sha256(subprocess.check_output(['git', 'show', m['submission_commit'] + ':' + str(folder / 'run.py')])).hexdigest() == m['script_sha256']
    bundle = unpack(folder / 'run.py'); spec = bundle['spec']
    assert {n: hashlib.sha256(s.encode()).hexdigest() for n, s in bundle['files'].items()} == m['source_hashes'] == spec['source_hashes']
    for pin in m['inputs']: assert sha(pin['ref']) == pin['sha256']
    for pin in m['outputs']:
        assert sha(pin['path']) == pin['sha256'] and Path(pin['path']).stat().st_size == pin['bytes']
    result_path = folder / 'collected' / m['result_path']; r = read(result_path)
    assert any(p['path'] == str(result_path) for p in m['outputs'])
    for pin in r['files']:
        p = result_path.parent / pin['path']
        assert sha(p) == pin['sha256'] and p.stat().st_size == pin['bytes']
    assert r['status'] == 'COMPLETE_AUDIOSR_ENVIRONMENT' and not r.get('error')
    assert r['source_hashes'] == spec['source_hashes'] and r['source_commit'] == spec['source_commit']
    assert r['base_archive_verified'] == spec['base_archive']
    assert r['base_result_sha256'] == spec['base_result_sha256'] and r['assets_sha256'] == spec['assets_sha256']
    assert r['upstream_source_hashes_verified'] == len(spec['upstream_file_hashes'])
    assert r['model_calls'] == r['metric_calls'] == r['gpu_h'] == 0
    assert r['audio_accessed'] is r['model_weights_accessed'] is r['official_test_accessed'] is False
    assert r['quality_verdict'] == 'NOT_MEASURED' and r['cpu_feasibility_only'] and r['remedy'] == 1
    assert [s['step'] for s in r['steps']] == ['install', 'pip-check', 'config-import']
    assert all(s['returncode'] == 0 for s in r['steps'])
    assert 'No broken requirements found' in (result_path.parent / 'pip-check.log').read_text()
    imported = read(result_path.parent / 'import-result.json')
    assert imported == r['imported'] and imported['imports_pass']
    assert imported['model_instantiated'] is imported['audio_accessed'] is False
    assert imported['config_targets'] == spec['config_targets'] and len(imported['config_targets']) == 4
    assert imported['python'].startswith('3.10.19 ')
    normalize = lambda d: {re.sub(r'[-_.]+', '-', k).lower(): v for k, v in d.items()}
    before = normalize(spec['base_packages']); after = normalize(imported['packages'])
    added = {p['name']: p['version'] for p in spec['wheels']}
    assert not set(before).intersection(added) and after == dict(before, **added)
    assert r['base_packages_unchanged'] and r['added_packages'] == added
    downloads = read(result_path.parent / 'download-receipt.json')
    assert downloads == [{k: p[k] for k in ['name', 'version', 'sha256', 'bytes']} for p in spec['wheels']]
    lock_path = result_path.parent / 'requirements-lock.txt'
    assert sha(lock_path) == r['requirements_lock_sha256']
    old_lock = Path('outputs/v25/jobs/v26-generality-audiosr-env-r1/collected/audiosr-env/requirements-lock.txt')
    assert sha(old_lock) == spec['base_lock_sha256'] and lock_path.read_text().startswith(old_lock.read_text())
    archive = r['environment_archive']
    assert archive['path'] == 'runtime.tar.gz' and archive['bytes'] > 0 and len(archive['sha256']) == 64
    assert not (result_path.parent / archive['path']).exists()
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), status='PASS_CPU_CONFIG_IMPORT_ONLY',
        job=folder.name, ref=m['kernel_ref'], submission_commit=m['submission_commit'],
        script_sha256=m['script_sha256'], result_sha256=sha(result_path), source_commit=r['source_commit'],
        output_hashes=len(m['outputs']), result_file_hashes=len(r['files']),
        requirements_lock_sha256=sha(lock_path), environment_archive=archive,
        base_packages_unchanged=True, base_packages_count=len(before), added_packages=added,
        config_targets=imported['config_targets'], worker_wall_s=r['wall_s'], remedy=1,
        scientific_compute_local=False, model_calls=0, audio_accessed=False,
        gpu_fit_or_cost_measured=False, quality_measured=False)
    target = Path('outputs/v29/provenance/audiosr_dependency_remedy_verified.json')
    assert not target.exists()
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(dict(status=receipt['status'], output_hashes=receipt['output_hashes'], added_packages=added)))


if __name__ == '__main__':
    main()
