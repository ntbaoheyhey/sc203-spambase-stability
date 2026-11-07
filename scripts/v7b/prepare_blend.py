"""Seal a validation-only blend job and optionally submit it privately."""

import argparse
import base64
import io
from pathlib import Path
import subprocess
import zipfile

from sonic_panel.kaggle_accounts import authenticate
from sonic_refine.common import now, read_json, sha, write_json


def main(out, push):
    root = Path('outputs/v5_panel_20261106T025157Z')
    folder = out / 'blend-a1'
    if folder.exists():
        raise ValueError('Attempt already exists; reconcile it instead of submitting again')
    folder.mkdir(parents=True)
    method = read_json(out / 'method-lock.json')
    assert sha(method['method']) == method['method_sha256']
    b1 = root / 'b1/download/outputs' / root.name / 'b1/panel'
    verification = read_json(root / 'b1/verification.json')
    assert verification['status'] == 'verified'
    files = verification['files']
    for name, expected in files.items():
        assert sha(b1 / name) == expected, name
    paths = [Path(name) for name in subprocess.check_output(['git', 'ls-files'], text=True).splitlines()
             if name.startswith(('src/sonic_refine/', 'src/sonic_panel/', 'vendor/sonicmaster/'))]
    paths += [Path('scripts/v7b/blend_worker.py'), Path(method['method'])]
    spec = {'phase': 'F1_validation_blends', 'alphas': [0, 0.25, 0.5, 0.75, 1, 1.25],
            'rows': read_json(b1 / 'input_manifest.json')['rows'], 'b1_files': files,
            'source_files': {str(path): sha(path) for path in paths},
            'method_sha256': method['method_sha256'],
            'packages': read_json(b1 / 'capability.json')['packages'],
            'b1_verification_sha256': sha(root / 'b1/verification.json')}
    assert len(spec['rows']) == 64 and all(row['split'] == 'validation' for row in spec['rows'])
    write_json(folder / 'spec.json', spec)
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, 'w', zipfile.ZIP_DEFLATED) as archive:
        for path in paths:
            archive.write(path, str(path))
        archive.write(folder / 'spec.json', 'spec.json')
    (folder / 'bundle.zip').write_bytes(stream.getvalue())
    manifest = root / 'b1/assets-status/outputs' / root.name / 'b1/offline-assets/manifest.json'
    script = Path('scripts/v7b/kaggle_blend.py').read_text()
    for old, new in {'__BUNDLE_BASE64__': base64.b64encode(stream.getvalue()).decode(),
                     '__BUNDLE_SHA256__': sha(folder / 'bundle.zip'),
                     '__OUT_REL__': str(folder / 'result'),
                     '__ASSET_MANIFEST_SHA256__': sha(manifest)}.items():
        script = script.replace(old, new)
    compile(script, 'run.py', 'exec')
    (folder / 'run.py').write_text(script)
    metadata = {'id': 'aajayagh/sc203-v7b-validation-blends-20261107-a1',
                'title': 'SC203 v7b validation blend metrics 20261107 a1', 'code_file': 'run.py',
                'language': 'python', 'kernel_type': 'script', 'is_private': True,
                'enable_gpu': True, 'enable_internet': False, 'dataset_sources': [],
                'kernel_sources': ['aajayagh/sc203-v5-b1-panel-20261106-a1',
                                   'aajayagh/sc203-v5-offline-assets-20261106-a1'],
                'competition_sources': []}
    write_json(folder / 'kernel-metadata.json', metadata)
    ledger = read_json(root / 'b2/budget-ledger.json')
    assert 'sweep-a6' in ledger['attempts']
    assert ledger['charged_t4_hours'] + 2 + 3 <= ledger['phase_cap_t4_hours'] == 36
    write_json(folder / 'budget-gate.json', {'utc': now(), 'decision': 'within_cap',
               'charged_t4_hours': ledger['charged_t4_hours'], 'maximum_charge_t4_hours': 2,
               'b3_reserve_t4_hours': 3, 'phase_cap_t4_hours': 36,
               'ledger_sha256': sha(root / 'b2/budget-ledger.json')})
    write_json(folder / 'build.json', {'utc': now(), 'script_sha256': sha(folder / 'run.py'),
               'bundle_sha256': sha(folder / 'bundle.zip'), 'spec_sha256': sha(folder / 'spec.json'),
               'commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
               'hard_seconds': 3600, 'new_inference': False, 'heldout_scored': False})
    if not push:
        return
    api = authenticate('aajayagh')
    quota = api.quota_view()
    gpu = quota.gpu_quota
    snapshot = {'utc': now(), 'account': 'aajayagh', 'refresh_utc': str(quota.quota_refresh_time),
                'used_hours': gpu.time_used.total_seconds() / 3600,
                'available_hours': (gpu.total_time_allowed - gpu.time_used - gpu.time_reserved).total_seconds() / 3600}
    assert snapshot['available_hours'] >= 2
    write_json(folder / 'quota-before.json', snapshot)
    write_json(folder / 'submission-intent.json', {'utc': now(), 'kernel': metadata['id'],
               'script_sha256': sha(folder / 'run.py'), 'status': 'submission_pending'})
    response = api.kernels_push(str(folder), timeout='3600', acc='NvidiaTeslaT4')
    write_json(folder / 'submission.json', {'utc': now(), 'response': response.to_dict()})
    remote = folder / 'remote'
    actual_ref = '/'.join(response.to_dict()['url'].split('/')[-2:])
    if actual_ref.split('/')[0] != 'aajayagh':
        raise ValueError('Unexpected remote owner')
    api.kernels_pull(actual_ref, str(remote), metadata=True)
    actual = read_json(remote / 'kernel-metadata.json')
    assert actual['id'] == actual_ref
    for key in ['is_private', 'enable_gpu', 'enable_internet', 'kernel_sources', 'dataset_sources']:
        assert sorted(actual[key]) == sorted(metadata[key]) if isinstance(metadata[key], list) else actual[key] == metadata[key]
    assert sha(remote / actual['code_file']) == sha(folder / 'run.py')
    write_json(folder / 'identity-verified.json', {'utc': now(), 'status': 'verified_private_offline',
               'kernel': actual_ref, 'script_sha256': sha(folder / 'run.py')})
    print({'kernel': actual_ref, 'status': api.kernels_status(actual_ref).status.name})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--push', action='store_true')
    args = parser.parse_args()
    main(args.out, args.push)
