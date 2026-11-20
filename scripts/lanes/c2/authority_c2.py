"""Fail-closed C2 package admission before any scientific work is unlocked."""
import hashlib
from pathlib import Path
import subprocess

from account_pool_c2 import c2_guard
from dispatch_io_c2 import read_json

INFRASTRUCTURE = {'bootstrap', 'guard-tests', 'metadata-audit', 'design-power', 'iad-mechanics'}


def admission(root, folder, manifest):
    c2_guard(manifest['account'], manifest['kernel_ref'])
    assert manifest.get('lane') == 'C2', 'Explicit C2 ownership required'
    assert manifest.get('purpose') in INFRASTRUCTURE, 'Science locked until blind prereg and cohort authority exist'
    assert manifest.get('data_scope') == 'NONE', 'Infrastructure cannot expose audio outcomes'
    metadata = read_json(folder/'kernel-metadata.json')
    assert metadata['id'] == manifest['kernel_ref'] and metadata['is_private'] is True
    assert metadata['title'] == metadata['id'].split('/')[1], 'New-kernel title must equal exact slug; Kaggle derives initial ref from title'
    assert metadata['enable_gpu'] is False, 'Initial infrastructure packages are CPU only'
    assert not metadata.get('competition_sources'), 'No official competition test input'
    assert all('test' not in ref.lower() for ref in metadata['kernel_sources']), 'No test kernels in infrastructure'
    if manifest['purpose'] == 'iad-mechanics':
        assert manifest.get('synthetic_only') is True, 'Mechanics must not read scientific waveforms'
        assert manifest.get('authority_path') == 'docs/lanes/c2/REQUEST_C2_v33.md'
        assert metadata['kernel_sources'] == ['aajayagh/sc203-v25-k0-stage-aajayagh-r1']
        assert not metadata['dataset_sources'], 'Only pinned model assets for mechanics'
        assert any(p['ref'] == manifest['authority_path'] for p in manifest['inputs'])
    if manifest['purpose'] == 'design-power':
        assert not metadata['dataset_sources'] and not metadata['kernel_sources'], 'Synthetic power has no data mounts'
        assert metadata.get('enable_internet') is False, 'Synthetic power is offline'
        assert manifest.get('synthetic_only') is True, 'Power must not use observed outcome data'
        assert manifest.get('design_plan_path') == 'docs/lanes/c2/POWER_PLAN.md'
        assert any(p['ref'] == manifest['design_plan_path'] for p in manifest['inputs']), 'Commit/pin prospective power plan'
    for pin in manifest.get('inputs', []):
        relative = Path(pin['ref'])
        assert not relative.is_absolute() and '..' not in relative.parts
        raw = (root/relative).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == pin['sha256'], 'Pinned input changed'
        assert subprocess.check_output(['git', 'show', 'HEAD:'+str(relative)], cwd=root) == raw, 'Input must be committed'
    # Never allow another admission on an account with unresolved save intent.
    for path in (root/'outputs/lanes/c2/jobs').glob('*/manifest.json'):
        row = read_json(path)
        if row.get('account') == manifest['account']:
            assert row['status'] != 'SUBMITTING', 'Uncertain save holds account admission'

