"""Fail-closed v3 provenance checks. Metadata checks never open cohort audio.

Source assertions need human review: hashes prove integrity, not truth or rights.
Only the preregistered MUSDB processed-reference design is implemented here.
"""
import hashlib
import json
from pathlib import Path
import subprocess

from .common import digest

PROTOCOL = '8b32cdd282e226f8d75005e27546ea5e1922d02e'
SOURCE_ROOT = Path(__file__).resolve().parents[2]
LOCK_KEYS = ('cohort_lock', 'gate_lock', 'metric_tool_lock', 'device_lock', 'N_power', 'status')
PILOT_TEST = {f'{prefix}_Vocals_{suffix}' for prefix, suffix in
              [('nb', '054'), ('nb', '101'), ('nb', '095'), ('nb', '013'),
               ('str', '012'), ('str', '000'), ('str', '006'), ('str', '005')]}
CHECKPOINTS = {'denoise', 'vox_mss', 'bass_mss', 'uformer_vocals', 'uformer_bass'}


class Blocked(ValueError):
    pass


def require(value, reason):
    if not value:
        raise Blocked(reason)


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     allow_nan=False).encode()).hexdigest()


def design(config):
    return {k: v for k, v in config.items() if k not in LOCK_KEYS}


def local(root, name):
    path = Path(name)
    require(bool(name) and not path.is_absolute() and '..' not in path.parts,
            'Only project-relative paths without traversal are allowed')
    path = root / path
    require(path.resolve().is_relative_to(root.resolve()), 'Path escapes checkout')
    return path


def git(root, *args):
    return subprocess.check_output(['git', *args], cwd=root, text=True).strip()


def committed(root, name):
    path = local(root, name)
    try:
        blob = subprocess.check_output(['git', 'show', f'HEAD:{name}'], cwd=root,
                                       stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError as exc:
        raise Blocked(f'Uncommitted prerequisite: {name}') from exc
    require(path.is_file() and blob == path.read_bytes(), f'Dirty prerequisite: {name}')
    return path


def reference(root, ref, *, as_json=True):
    require(isinstance(ref, dict) and set(ref) == {'path', 'sha256'}, 'Missing path/SHA256 reference')
    path = committed(root, ref['path'])
    require(digest(path) == ref['sha256'], f'Hash mismatch: {ref["path"]}')
    return json.loads(path.read_text()) if as_json else path


def evidence(root, record):
    require(record.get('source_url', '').startswith('https://') and record.get('locator'),
            'Primary-source URL and exact locator required')
    reference(root, record['snapshot'], as_json=False)


def provenance(root, lock, config):
    require(lock['protocol_commit'] == PROTOCOL and lock['design_sha256'] == fingerprint(design(config)),
            'Lock belongs to a different protocol/design')
    require(lock.get('reviewer') and lock.get('reviewed_utc') and lock.get('rationale'),
            'Named human review, date and rationale required')
    require(lock.get('evidence'), 'Human decisions must cite source evidence')
    for item in lock['evidence']:
        evidence(root, item)


def validate_cohort(root, config):
    lock = reference(root, config['cohort_lock'])
    provenance(root, lock, config)
    require(lock['dataset'] == 'MUSDB18-HQ' and lock['target_semantics'] == 'processed_reference',
            'Other cohorts/estimands require a prospective amendment and validator')
    roster = reference(root, lock['roster'])
    require(len(roster) == 150 and len({r['song_id'] for r in roster}) == 150,
            'Complete official 150-song roster required')
    for row in roster:
        evidence(root, row['identity_source'])
        require(row['canonical_song_id'] and row['duration_samples'] > 0, 'Verified identity/duration required')
    require(len({r['canonical_song_id'] for r in roster}) == 150, 'Cross-split aliases or duplicate songs')
    train = sorted([r['song_id'] for r in roster if r['official_subset'] == 'train'],
                   key=lambda s: (hashlib.sha256(f'203:{s}'.encode()).hexdigest(), s))
    test = {r['song_id'] for r in roster if r['official_subset'] == 'test'}
    require(len(train) == 100 and len(test) == 50, 'Official 100/50 split required')
    split = {s: ('train' if i < 80 else 'validation') for i, s in enumerate(train)} | {s: 'test' for s in test}
    by_song = {r['song_id']: r for r in roster}
    identity = reference(root, lock['identity_audit'])
    require(set(identity['pilot_test']) == PILOT_TEST, 'All eight previously viewed pilot test clips need official mapping')
    pilot = set()
    for item in identity['pilot_test'].values():
        evidence(root, item)
        require(item['canonical_song_id'], 'Pilot song identity unresolved')
        pilot.add(item['canonical_song_id'])
    test_ids = {by_song[s]['canonical_song_id'] for s in test}
    require(not test_ids & pilot, 'Previously seen pilot test song in prospective test')
    require(set(identity['pretraining']) == set(config['separators']), 'Audit both pretrained systems')
    for model, item in identity['pretraining'].items():
        evidence(root, item)
        require(item['complete'] is True and item['checkpoint_revision'] ==
                json.loads(committed(root, 'configs/artifact_pins.json').read_text())[model + '_checkpoint_revision'],
                'Complete checkpoint-specific training roster/alias audit required')
        require(not test_ids & set(item['canonical_song_ids']), f'{model} pretraining overlap')
    licenses = reference(root, lock['licenses'])
    require(set(licenses) == set(by_song), 'Per-song license coverage required')
    for item in licenses.values():
        evidence(root, item)
        require(item['research_use_permitted'] is True and item['attribution'] and item['terms'],
                'Research rights or attribution unresolved')
    manifest = reference(root, lock['manifest'])
    excluded = lock['excluded_songs']
    require(set(excluded) <= set(by_song) and all(excluded.values()), 'Document every eligibility exclusion')
    require(not set(excluded) & test, 'Official 50 test songs cannot meet minimum after exclusions')
    expected = {(s, stem, f'{s}:{i}') for s in by_song if s not in excluded
                for stem in config['stems'] for i in range(3)}
    observed, hashes, intervals = set(), {}, {}
    for row in manifest:
        song, stem, clip = row['song_id'], row['stem'], row['clip_id']
        key = (song, stem, clip)
        require(key in expected and key not in observed, 'Missing/duplicate/unregistered manifest cell')
        observed.add(key)
        source = by_song[song]
        require(row['split'] == split[song] and row['canonical_song_id'] == source['canonical_song_id'] and
                row['source_subset'] == source['official_subset'], 'Identity or official split mismatch')
        require(row['target_semantics'] == 'processed_reference' and row['sample_rate'] == 44100 and row['channels'] == 2,
                'Only locked stereo processed references at 44100 Hz')
        index = int(clip.rsplit(':', 1)[1])
        length = 441000
        start = int((source['duration_samples'] - length) * [.1, .5, .9][index])
        require(source['duration_samples'] >= length and row['start_sample'] == start and row['samples'] == length,
                'Clip must follow preregistered 10/50/90-percent rule')
        spans = intervals.setdefault((song, stem), [])
        require(all(start + length <= a or start >= b for a, b in spans), 'Overlapping clips')
        spans.append((start, start + length))
        for kind in ('mixture', 'target'):
            local(root, row[kind])  # no stat/hash/read of audio before the receipt
            value = row[kind + '_sha256']
            require(len(value) == 64 and all(c in '0123456789abcdef' for c in value), 'Audio SHA256 required')
            require(value not in hashes or hashes[value] == song, 'Cross-song audio duplicate')
            hashes[value] = song
    require(observed == expected, 'Incomplete manifest')
    for part in ('train', 'validation', 'test'):
        for stem in config['stems']:
            rows = [r for r in manifest if r['split'] == part and r['stem'] == stem]
            require(len(rows) >= 30 and len({r['song_id'] for r in rows}) >= 15, 'Insufficient split/stem cohort')
    return lock, manifest


def validate_tools(root, config):
    lock = reference(root, config['metric_tool_lock'])
    provenance(root, lock, config)
    require(lock['primary'] == config['primary_metric'] and lock['implemented_secondary'] == ['snr_db', 'lsd_db'],
            'Metric implementation differs from protocol')
    require(set(lock['not_run']) == {'bss_eval_sdr', 'visqol_audio'} and all(lock['not_run'].values()),
            'Unvalidated secondary tools must be explicitly reported not run')
    for name in ('src/msr_lab/metrics.py', 'src/msr_lab/study_audio.py', 'requirements-v3-gpu.txt'):
        require(name in lock['files'], 'Metric/adapter/environment file omitted')
    for name, sha in lock['files'].items():
        reference(root, {'path': name, 'sha256': sha}, as_json=False)
    require(lock['fixture_validation']['status'] == 'passed', 'Pinned tools require fixture validation')
    receipt = reference(root, lock['fixture_validation']['receipt'])
    require(receipt['command'] == 'make test' and receipt['exit_code'] == 0 and
            receipt['coverage_percent'] >= 90 and receipt['files'] == lock['files'],
            'Fixture receipt must bind a passing full CPU suite to the locked source files')
    require(subprocess.run(['git', 'merge-base', '--is-ancestor', receipt['commit'], 'HEAD'],
                           cwd=root, capture_output=True).returncode == 0,
            'Fixture source commit must be an ancestor')
    require(not git(root, 'diff', receipt['commit'], 'HEAD', '--', *lock['files']),
            'Tools changed since fixture validation')
    return lock


def runtime_snapshot():
    import importlib.metadata
    import platform
    import torch
    packages = {d.metadata['Name'].lower().replace('_', '-'): d.version for d in importlib.metadata.distributions()}
    try:
        driver = subprocess.check_output(['nvidia-smi', '--query-gpu=driver_version', '--format=csv,noheader'],
                                         text=True, stderr=subprocess.DEVNULL).strip().splitlines()
    except (OSError, subprocess.CalledProcessError):
        driver = None
    return {'python': platform.python_version(), 'platform': platform.system(), 'driver': driver,
            'packages': dict(sorted(packages.items())), 'cuda': torch.version.cuda,
            'cudnn': torch.backends.cudnn.version(),
            'gpu': torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
            'capability': list(torch.cuda.get_device_capability(0)) if torch.cuda.is_available() else None}


def validate_device(root, config, runtime):
    lock = reference(root, config['device_lock'])
    provenance(root, lock, config)
    require(lock['runtime'] == runtime and runtime['gpu'] is not None and runtime['platform'] == 'Linux',
            'Runtime must exactly match committed Linux/CUDA receipt')
    require(runtime['python'].startswith('3.11.') and runtime['cuda'] == '12.8' and runtime['driver'],
            'Python 3.11 / CUDA 12.8 / recorded NVIDIA driver required')
    for line in committed(root, 'requirements-v3-gpu.txt').read_text().splitlines():
        if not line or line.startswith('#'):
            continue
        name, version = line.split('==')
        actual = runtime['packages'].get(name.lower().replace('_', '-'))
        require(actual == version or (name == 'torch' and actual == version + '+cu128'),
                f'Runtime dependency differs from pinned requirement: {name}')
    require(lock['settings'] == {'device': 'cuda', 'precision': 'fp32', 'threads': 4,
                                'deterministic_algorithms': True, 'tf32': False,
                                'cudnn_benchmark': False, 'cublas_workspace_config': ':4096:8'},
            'Device settings are not the deterministic fp32 study settings')
    pins = json.loads(committed(root, 'configs/artifact_pins.json').read_text())
    require(set(lock['checkpoints']) == CHECKPOINTS, 'Exactly five pinned model checkpoints required')
    for name, item in lock['checkpoints'].items():
        revision = pins['uformer_checkpoint_revision' if name.startswith('uformer_') else 'xlance_checkpoint_revision']
        require(item['revision'] == revision and item['path'] == f'checkpoints/{name}.pth', 'Wrong checkpoint pin/path')
        evidence(root, item)
        require(digest(local(root, item['path'])) == item['sha256'], 'Checkpoint bytes differ from source checksum')
    for name in ('music-source-restoration', 'xlance-msr'):
        vendor = local(root, f'third_party/{name}')
        require(git(vendor, 'rev-parse', 'HEAD') == pins[name + '_git_commit'] and
                not git(vendor, 'status', '--porcelain'), 'Vendor checkout must be pinned and clean')
    return lock


def validate_base(root, config, runtime):
    require(root.resolve() == SOURCE_ROOT, 'Run from the checkout installed into this interpreter; no hidden editable source')
    require(not git(root, 'status', '--porcelain', '--untracked-files=no'), 'Tracked working tree must be clean')
    require(not git(root, 'ls-files', '--others', '--exclude-standard', '--', 'src', 'scripts', 'configs'),
            'Untracked executable/config inputs are forbidden')
    require(subprocess.run(['git', 'merge-base', '--is-ancestor', PROTOCOL, 'HEAD'], cwd=root).returncode == 0,
            'Protocol commit must be an ancestor')
    original = json.loads(git(root, 'show', PROTOCOL + ':configs/research_v3.json'))
    require(design(original) == design(config), 'Design changed without an implemented prospective amendment')
    require(git(root, 'show', PROTOCOL + ':configs/artifact_pins.json') ==
            committed(root, 'configs/artifact_pins.json').read_text().strip(), 'Checkpoint/upstream pins changed')
    for name in ('configs/research_v3.json', 'docs/PREREGISTRATION.md', 'docs/DEVIATIONS.md', 'docs/DATA.md'):
        committed(root, name)
    for key in ('cohort_lock', 'metric_tool_lock', 'device_lock'):
        require(config.get(key) is not None, f'{key} is null; confirmation CLOSED')
        path = config[key]['path']
        commit = git(root, 'log', '-1', '--format=%H', '--', path)
        require(commit and commit != PROTOCOL and subprocess.run(
            ['git', 'merge-base', '--is-ancestor', PROTOCOL, commit], cwd=root).returncode == 0,
            f'{key} must be committed after protocol')
    cohort, manifest = validate_cohort(root, config)
    tools = validate_tools(root, config)
    device = validate_device(root, config, runtime)
    return {'cohort': cohort, 'manifest': manifest, 'tools': tools, 'device': device}
