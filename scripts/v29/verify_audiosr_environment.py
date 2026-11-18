"""Verify CPU environment metadata; never import the model or fetch its archive."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path[:0] = ['scripts/v25', 'scripts/v24']
from prepare_t0 import unpack


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    folder = Path('outputs/v25/jobs/v26-generality-audiosr-env-r1')
    manifest = read(folder / 'manifest.json')
    metadata = read(folder / 'kernel-metadata.json')
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc']
    assert manifest['private_verified'] and metadata['is_private']
    assert not metadata['enable_gpu'] and not metadata['dataset_sources'] and not metadata['kernel_sources']
    assert manifest['account'] == 'mnhcutephoomaique'
    assert sha(folder / 'run.py') == manifest['script_sha256']
    committed = subprocess.check_output([
        'git', 'show', manifest['submission_commit'] + ':' + str(folder / 'run.py')])
    assert hashlib.sha256(committed).hexdigest() == manifest['script_sha256']
    bundle = unpack(folder / 'run.py')
    spec = bundle['spec']
    assert {n: hashlib.sha256(s.encode()).hexdigest() for n, s in bundle['files'].items()} == manifest['source_hashes'] == spec['source_hashes']
    for pin in manifest['inputs']:
        assert sha(pin['ref']) == pin['sha256'], pin['ref']
    for pin in manifest['outputs']:
        assert sha(pin['path']) == pin['sha256']
        assert Path(pin['path']).stat().st_size == pin['bytes']
    root = folder / 'collected/audiosr-env'
    result = read(root / 'result.json')
    for pin in result['files']:
        assert sha(root / pin['path']) == pin['sha256']
        assert (root / pin['path']).stat().st_size == pin['bytes']
    assert result['status'] == 'COMPLETE_AUDIOSR_ENVIRONMENT' and result['error'] is None
    assert result['source_commit'] == spec['assets']['source']['commit']
    assert result['assets_sha256'] == spec['assets_sha256'] == sha('outputs/v29/provenance/audiosr_environment_assets.json')
    assert result['model_calls'] == result['metric_calls'] == result['gpu_h'] == 0
    assert result['audio_accessed'] is result['model_weights_accessed'] is result['official_test_accessed'] is False
    assert result['quality_verdict'] == 'NOT_MEASURED' and result['cpu_feasibility_only']
    assert [s['step'] for s in result['steps']] == ['uv-version', 'create-venv', 'resolve', 'sync', 'pip-check', 'import']
    assert all(s['returncode'] == 0 for s in result['steps'])
    imported = read(root / 'import-result.json')
    assert imported == result['imported'] and imported['imports_pass']
    assert imported['model_instantiated'] is imported['audio_accessed'] is False
    assert imported['python'].startswith('3.10.19 ')
    packages = {k.lower().replace('_', '-'): v for k, v in imported['packages'].items()}
    expected = {'torch': '2.1.2+cu118', 'torchaudio': '2.1.2+cu118', 'torchvision': '0.16.2+cu118'}
    for constraint in spec['assets']['additional_constraints']:
        name, version = constraint.split('==')
        expected[name.lower().replace('_', '-')] = version
    assert all(packages[name] == version for name, version in expected.items())
    assert 'All installed packages are compatible' in (root / 'pip-check.log').read_text()
    lock = (root / 'requirements-lock.txt').read_text()
    assert '--hash=sha256:' in lock
    downloads = read(root / 'download-receipt.json')
    for name in ['python', 'uv', 'source']:
        assert downloads[name]['sha256'] == spec['assets'][name]['sha256']
    tokenizer = {Path(p['path']).name: p for p in downloads['tokenizer']}
    assert set(tokenizer) == {p['rfilename'] for p in spec['assets']['tokenizer']['files']}
    for pin in spec['assets']['tokenizer']['files']:
        assert tokenizer[pin['rfilename']]['bytes'] == pin['size']
        assert len(tokenizer[pin['rfilename']]['sha256']) == 64
    archive = result['environment_archive']
    assert archive['path'] == 'runtime.tar.gz' and archive['bytes'] > 0 and len(archive['sha256']) == 64
    assert not (root / archive['path']).exists(), 'Runtime remains on the owning Kaggle account'
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), status='PASS_CPU_IMPORT_ONLY',
        job=folder.name, ref=manifest['kernel_ref'], submission_commit=manifest['submission_commit'],
        script_sha256=manifest['script_sha256'], manifest_sha256=sha(folder / 'manifest.json'),
        result_sha256=sha(root / 'result.json'), output_hashes=len(manifest['outputs']),
        result_file_hashes=len(result['files']), source_commit=result['source_commit'],
        assets_sha256=result['assets_sha256'], requirements_lock_sha256=sha(root / 'requirements-lock.txt'),
        packages_checked=expected, packages_reported=len(packages), worker_wall_s=result['wall_s'],
        environment_archive=archive, archive_validation='Worker SHA/size receipt verified; archive stays remote. Rehash same-owner mount before GPU model load.',
        scientific_compute_local=False, model_calls=0, audio_accessed=False,
        gpu_fit_or_cost_measured=False, quality_measured=False, cost_probe_requires_separate_prereg=True)
    target = Path('outputs/v29/provenance/audiosr_environment_verified.json')
    assert not target.exists(), 'Preserve the original verification receipt'
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({k: receipt[k] for k in ['status', 'output_hashes', 'result_file_hashes', 'packages_reported', 'worker_wall_s']}))


if __name__ == '__main__':
    main()
