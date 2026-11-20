"""Fail-closed C4 authority, filesystem, science and source-byte guards."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
LANES = Path.home() / 'Documents/ChatGPT/sc203-lanes'
LEASES = LANES / 'ACCOUNT_LEASES.json'
JOBS = Path('outputs/lanes/c4/jobs')
BRANCH = 'lane/c4-baselines'
PUBLIC_INTAKE_AUTHORITY = dict(
    phase='public-reproduction-intake', official_split='validation',
    purpose='E3 released-baseline reproduction input inventory only',
    dataset_repo='yongyizang/MSRBench',
    dataset_revision='1b7087548d99cda8cec39be8525532bf67cce2af',
    archive='Vocals.zip', archive_bytes=3398309544,
    archive_sha256='3127ab0cb665a95dce7de35b945b40cec36d23c1ff66f764c55f148d4795ff85',
    selection='all250-vocals-DT0-and-targets',
    c2_dependent=False, model_calls=0, metric_calls=0, training_steps=0)


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stop_guard(root=ROOT, lanes=LANES):
    project = root.parent.parent if root.parent.name == '.worktrees' else root
    require(not any(p.is_file() for p in [root/'STOP', project/'STOP', lanes/'STOP_ALL', lanes/'STOP_C4']),
            'Active C4 STOP file')


def validate_lease(record, account=None, kernel_ref=None):
    require(record.get('authority') == 'C1' and isinstance(record.get('version'), int)
            and record['version'] >= 1, 'Invalid lease authority/version')
    leases = record.get('leases', {})
    require('C4' in leases and isinstance(leases['C4'], list), 'C4 lease not assigned')
    all_accounts = [a for values in leases.values() for a in values]
    require(len(all_accounts) == len(set(all_accounts)), 'Overlapping account leases')
    if account is not None:
        require(account in leases['C4'], 'Account is not leased to C4')
    if kernel_ref is not None:
        require(account is not None and kernel_ref.startswith(account+'/sc203-c4-')
                and kernel_ref.count('/') == 1, 'Kernel is outside C4 prefix')
        require(not any(r.get('kernel_ref') == kernel_ref for r in record.get('c1_residual', [])),
                'C1 residual cannot be mutated by C4')
    return record


def c4_guard(account=None, kernel_ref=None):
    stop_guard()
    # Never cache this file: C1 is the sole lease authority.
    return validate_lease(json.loads(LEASES.read_text()), account, kernel_ref)


def check_local(root):
    root = Path(root).resolve()
    stop_guard(root)
    require(shutil.disk_usage(root).free >= 50_000_000_000, 'Disk below 50 GB hard stop')
    require(Path.cwd().resolve() == root, 'Run from the C4 worktree root')
    branch = subprocess.check_output(['git', 'branch', '--show-current'], cwd=root, text=True).strip()
    require(branch == BRANCH, 'Wrong branch for C4 mutation')


def job_folder(root, folder):
    root = Path(root).resolve()
    absolute = (root/folder).resolve()
    relative = absolute.relative_to(root)
    require(relative.parent == JOBS and relative.name.startswith('c4-'), 'Outside C4 job root')
    require(not (root/relative).is_symlink(), 'Symlinked job folder')
    return relative


def science_allowed(manifest):
    authority = manifest.get('authority', {})
    phase = authority.get('phase')
    require(manifest.get('new_test_compute') is False, 'Official test compute is forbidden')
    if phase == 'v33-pool-train':
        from src.lanes.c4.baselines.v33_training import training_authority
        training_authority(manifest)
        return True
    if phase == 'v33-dft0-render':
        from src.lanes.c4.baselines.v33_render_contract import render_authority
        render_authority(manifest)
        return True
    if phase == 'v33-dev-fit':
        from src.lanes.c4.baselines.v33_contract import validate_fit, canonical_hash
        inputs = validate_fit(manifest.get('v33_input_manifest', {}))
        require(canonical_hash(inputs) == authority.get('input_manifest_sha256'),
                'v33 input manifest changed')
        require(authority.get('study') == 'v33' and authority.get('split') == 'DEV_FIT'
                and authority.get('official_split') == 'train', 'v33 DEV_FIT authority required')
        require(authority.get('arm') in {'BLEND_M1', 'POST', 'D3'}, 'Unknown fixed v33 arm')
        return True
    # C1-012/C2-020 bind prereg3e9226296718fe2bfca42ed3be90e636d5daee23 to N.
    # A separately authorized future study needs a prospective admission revision;
    # adding cohort/freeze metadata alone must never reopen the killed experiment.
    require(phase not in {'dev', 'confirm'}, 'C2 N disposition prohibits C4 dev/confirm compute')
    if phase == 'public-reproduction-intake':
        require(authority == PUBLIC_INTAKE_AUTHORITY,
                'Public intake must match the exact validation inventory-only authority')
        return True
    if phase == 'public-reproduction-baseline':
        from public_baseline_guard import PUBLIC_BASELINE_AUTHORITY
        require(authority == PUBLIC_BASELINE_AUTHORITY,
                'Public baseline must match the exact fixed validation protocol')
        return True
    require(authority.get('official_split') == 'train', 'Only official TRAIN inputs are admitted for this phase')
    require(phase in {'guard-test', 'bootstrap', 'parity', 'smoke', 'dev', 'confirm'}, 'Unknown C4 phase')
    if phase in {'dev', 'confirm'}:
        require(authority.get('cohort_locked') is True and len(authority.get('cohort_sha256', '')) == 64,
                'C2 cohort pin missing')
        require(authority.get('harness_merged') is True and len(authority.get('harness_commit', '')) == 40,
                'C1-merged harness pin missing')
    if phase == 'confirm':
        require(authority.get('c4_freeze') and authority.get('c2_freeze')
                and authority.get('confirm_once_receipt'), 'Both freezes and confirm-once reservation required')
        # Confirmation admission is intentionally not implemented before freezes.
        raise RuntimeError('Confirm admission remains locked pending reviewed one-pass ledger')
    return True


def validate_public_intake_proof(root, manifest):
    pin = manifest.get('guard_proof', {})
    path = Path(pin.get('path', ''))
    require(not path.is_absolute() and '..' not in path.parts
            and path.parent == Path('outputs/lanes/c4/provenance'), 'Public intake guard proof missing')
    require(sha(root/path) == pin.get('sha256'), 'Public intake guard proof changed')
    proof = json.loads((root/path).read_text())
    require(proof.get('all_pass') is True and proof.get('private_verified') is True
            and proof.get('phase') == 'guard-test', 'Public intake requires verified remote guards')
    names = ['scripts/lanes/c4/guards.py', 'tests/lanes/c4/test_guards.py']
    if manifest.get('authority', {}).get('phase') == 'public-reproduction-baseline':
        names += ['scripts/lanes/c4/public_baseline_guard.py',
                  'tests/lanes/c4/test_public_baseline_guard.py', 'scripts/lanes/c4/guard_worker.py']
    for name in names:
        require(proof['source_hashes'].get(name) == sha(root/name),
                'Public intake guard tests do not cover current source')
    require(any(p['ref'] == path.as_posix() and p['sha256'] == pin['sha256']
                for p in manifest.get('inputs', [])), 'Guard proof must be a committed input pin')


def pre_submit(root, folder, manifest):
    check_local(root)
    job_folder(root, folder)
    c4_guard(manifest['account'], manifest['kernel_ref'])
    science_allowed(manifest)
    if manifest['authority']['phase'] == 'v33-dft0-render':
        from package_c4 import unpack
        from src.lanes.c4.baselines.v33_render_contract import render_authority, validate_render_inputs
        from src.lanes.c4.baselines.v33_dft0_delivery import validate_delivery
        payload = unpack(root/folder/'run.py'); spec = payload['spec']
        contract = render_authority(manifest)
        require(spec['render_contract'] == contract, 'Executable render contract changed')
        deliveries = []
        for field in ['training_delivery_path', 'renderer_delivery_path']:
            name = spec[field]
            require(name.startswith('outputs/lanes/c4/') and '..' not in Path(name).parts,
                    'Renderer delivery must remain inside the C4 prefix')
            require(payload['files'][name] == (root/name).read_text(), 'Renderer delivery bytes changed')
            deliveries.append(json.loads(payload['files'][name]))
        validate_delivery(deliveries[0])
        validate_render_inputs(contract, *deliveries, spec['input_manifest'])
        pin = manifest['render_guard_proof']; proof_path = Path(pin['path'])
        require(proof_path.parent == Path('outputs/lanes/c4/provenance') and sha(root/proof_path) == pin['sha256'],
                'Renderer proof missing or changed')
        proof = json.loads((root/proof_path).read_text())
        require(proof.get('all_pass') is True and proof.get('private_verified') is True
                and proof.get('phase') == 'guard-test', 'Verified remote render controls required')
        for name in ['scripts/lanes/c4/guards.py', 'scripts/lanes/c4/job_c4.py',
                     'scripts/lanes/c4/v33_dft0_render_worker.py',
                     'src/lanes/c4/baselines/v33_render_contract.py', 'tests/lanes/c4/test_v33_render.py']:
            require(proof['source_hashes'].get(name) == sha(root/name), 'Renderer controls are stale: '+name)
    if manifest['authority']['phase'] == 'v33-pool-train':
        from package_c4 import unpack
        from src.lanes.c4.baselines.v33_dft0_delivery import validate_delivery
        payload = unpack(root/folder/'run.py')
        delivery_path = manifest['delivery_path']
        require(delivery_path.startswith('outputs/lanes/c4/') and '..' not in Path(delivery_path).parts,
                'Training delivery must remain in the C4 prefix')
        delivery = validate_delivery(json.loads(payload['files'][delivery_path]))
        require(delivery['training_contract'] == manifest['training_contract']
                == payload['spec']['training_contract'], 'Executable training contract mismatch')
        require(payload['files'][delivery_path] == (root/delivery_path).read_text(), 'Training delivery bytes changed')
        pin = manifest['training_guard_proof']; proof_path = Path(pin['path'])
        require(proof_path.parent == Path('outputs/lanes/c4/provenance')
                and sha(root/proof_path) == pin['sha256'], 'Training proof missing or changed')
        proof = json.loads((root/proof_path).read_text())
        require(proof.get('all_pass') is True and proof.get('private_verified') is True
                and proof.get('phase') == 'guard-test', 'Verified remote training controls required')
        if delivery.get('schema') == 'sc203-c4-dft0-e3-v1':
            from src.lanes.c4.baselines.v33_e3_delivery import validate_e3_proof
            validate_e3_proof(root, proof)
        for name in ['scripts/lanes/c4/guards.py', 'scripts/lanes/c4/job_c4.py',
                     'src/lanes/c4/baselines/v33_training.py',
                     'src/lanes/c4/baselines/v33_dft0_delivery.py',
                     'src/lanes/c4/baselines/dft0_command.py']:
            require(proof['source_hashes'].get(name) == sha(root/name), 'Training controls are stale: '+name)
    if manifest['authority']['phase'] in {'public-reproduction-intake', 'public-reproduction-baseline'}:
        validate_public_intake_proof(root, manifest)
    if manifest['authority']['phase'] == 'public-reproduction-baseline':
        from public_baseline_guard import validate_public_baseline, validate_public_baseline_mounts
        validate_public_baseline(root, manifest)
        validate_public_baseline_mounts(json.loads((root/folder/'kernel-metadata.json').read_text()), manifest)
    for pin in manifest.get('inputs', []):
        path = Path(pin['ref'])
        require(not path.is_absolute() and '..' not in path.parts, 'Nonrelative source pin')
        require(sha(root/path) == pin['sha256'], 'Source pin changed: '+str(path))
        committed = subprocess.check_output(['git', 'show', 'HEAD:'+path.as_posix()], cwd=root)
        require(committed == (root/path).read_bytes(), 'Uncommitted source pin: '+str(path))
    reading = [root/'docs/lanes/c4'/n for n in ['REQUEST_C4_v33.md', 'WAKE_READS.md',
               'STATE_C4.md', 'BASELINE_PLAN_v33.md', 'EVAL_CONTRACT.md']]
    reading.append(LANES/'INBOX_C4.md')
    manifest['c4_pre_submit_readback'] = [
        dict(name=p.name, sha256=sha(p)) for p in reading]
    manifest['c4_readback_utc'] = datetime.now(timezone.utc).isoformat()
