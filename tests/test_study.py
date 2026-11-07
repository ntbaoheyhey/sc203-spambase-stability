"""CPU-only synthetic fixtures. No real cohort, gate lock, model or GPU run."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np
import pytest

from msr_lab import study, study_audio as audio, study_locks as locks, study_selection as selection, study_outputs
from msr_lab.common import digest
from msr_lab.models import ModelStore
from msr_lab.provenance import write_json

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / 'configs/research_v3.json').read_text())


def commit(root):
    for args in (['add', '.'], ['-c', 'user.name=CPU Fixture', '-c', 'user.email=fixture@example.invalid',
                               'commit', '-qm', 'synthetic fixture']):
        subprocess.run(['git', *args], cwd=root, check=True, capture_output=True)
    return locks.git(root, 'rev-parse', 'HEAD')


@pytest.fixture
def repository(tmp_path, monkeypatch):
    subprocess.run(['git', 'init', '-q'], cwd=tmp_path, check=True)
    (tmp_path / 'configs').mkdir()
    (tmp_path / 'docs').mkdir()
    for name in ('PREREGISTRATION', 'DEVIATIONS', 'DATA'):
        (tmp_path / f'docs/{name}.md').write_text('CPU fixture only\n')
    write_json(tmp_path / 'configs/research_v3.json', CONFIG)
    (tmp_path / 'configs/artifact_pins.json').write_text((ROOT / 'configs/artifact_pins.json').read_text())
    sha = commit(tmp_path)
    monkeypatch.setattr(locks, 'PROTOCOL', sha)
    monkeypatch.setattr(locks, 'SOURCE_ROOT', tmp_path)
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_references_require_commit_hash_and_containment(repository):
    path = repository / 'docs/DATA.md'
    ref = {'path': 'docs/DATA.md', 'sha256': digest(path)}
    assert locks.reference(repository, ref, as_json=False) == path
    with pytest.raises(locks.Blocked, match='Hash mismatch'):
        locks.reference(repository, ref | {'sha256': '0' * 64})
    path.write_text('modified')
    with pytest.raises(locks.Blocked, match='Dirty'):
        locks.reference(repository, ref)
    with pytest.raises(locks.Blocked, match='Uncommitted'):
        locks.committed(repository, 'missing.json')
    for name in ('../outside', str(repository.resolve())):
        with pytest.raises(locks.Blocked, match='relative'):
            locks.local(repository, name)
    (repository / 'escape').symlink_to(repository.parent, target_is_directory=True)
    with pytest.raises(locks.Blocked, match='escapes'):
        locks.local(repository, 'escape/file')
    with pytest.raises(locks.Blocked, match='reference'):
        locks.reference(repository, {'status': 'PASS'})


@pytest.fixture
def cohort(tmp_path, monkeypatch):
    """Invented metadata explicitly confined to an ephemeral fixture directory."""
    registry = {}
    def put(name, value):
        registry[name] = value
        return {'path': name, 'sha256': locks.fingerprint(value)}
    def ref(root, value, as_json=True):
        assert root == tmp_path
        if not as_json:
            return root / value['path']
        assert locks.fingerprint(registry[value['path']]) == value['sha256']
        return copy.deepcopy(registry[value['path']])
    monkeypatch.setattr(locks, 'reference', ref)
    snapshot = put('source.txt', 'INVENTED CPU FIXTURE; no research rights assertion')
    evidence = {'source_url': 'https://example.invalid/fixture', 'locator': 'fixture row', 'snapshot': snapshot}
    common = {'protocol_commit': locks.PROTOCOL, 'design_sha256': locks.fingerprint(locks.design(CONFIG)),
              'reviewer': 'CPU fixture', 'reviewed_utc': 'fixture', 'rationale': 'fixture only', 'evidence': [evidence]}
    roster = [{'song_id': f'fixture{i}', 'canonical_song_id': f'canonical{i}', 'duration_samples': 44100 * 100,
               'official_subset': 'train' if i < 100 else 'test', 'identity_source': evidence} for i in range(150)]
    train = sorted([r['song_id'] for r in roster[:100]], key=lambda s: hashlib.sha256(f'203:{s}'.encode()).hexdigest())
    splits = {s: 'train' if i < 80 else 'validation' for i, s in enumerate(train)}
    manifest = []
    for r in roster:
        s = r['song_id']
        for stem in CONFIG['stems']:
            for i, fraction in enumerate([.1, .5, .9]):
                manifest.append(dict(song_id=s, canonical_song_id=r['canonical_song_id'], stem=stem, clip_id=f'{s}:{i}',
                                     split=splits.get(s, 'test'), source_subset=r['official_subset'],
                                     target_semantics='processed_reference', sample_rate=44100, channels=2,
                                     samples=441000, start_sample=int((r['duration_samples'] - 441000) * fraction),
                                     mixture=f'data/{s}/mixture.wav', target=f'data/{s}/{stem}.wav',
                                     mixture_sha256=locks.fingerprint(s), target_sha256=locks.fingerprint(s + stem)))
    pins = json.loads((ROOT / 'configs/artifact_pins.json').read_text())
    (tmp_path / 'configs').mkdir()
    write_json(tmp_path / 'configs/artifact_pins.json', pins)
    monkeypatch.setattr(locks, 'committed', lambda root, name: root / name)
    identity = {'pilot_test': {c: evidence | {'canonical_song_id': 'pilot:' + c} for c in locks.PILOT_TEST},
                'pretraining': {m: evidence | {'complete': True, 'canonical_song_ids': ['pretraining-fixture'],
                                             'checkpoint_revision': pins[m + '_checkpoint_revision']} for m in CONFIG['separators']}}
    licenses = {r['song_id']: evidence | {'research_use_permitted': True, 'terms': 'fixture only',
                                         'attribution': 'fixture only'} for r in roster}
    lock = common | {'dataset': 'MUSDB18-HQ', 'target_semantics': 'processed_reference',
                     'roster': put('roster.json', roster), 'identity_audit': put('identity.json', identity),
                     'licenses': put('licenses.json', licenses), 'manifest': put('manifest.json', manifest), 'excluded_songs': {}}
    cfg = CONFIG | {'cohort_lock': put('cohort.json', lock)}
    return tmp_path, cfg, registry, put, evidence, common


def test_cohort_metadata_passes_without_opening_audio(cohort):
    root, cfg, _, _, _, _ = cohort
    lock, manifest = locks.validate_cohort(root, cfg)
    assert len(manifest) == 900 and not (root / 'data').exists()
    assert lock['target_semantics'] == 'processed_reference'


@pytest.mark.parametrize('case', ['alias', 'pilot', 'pretraining', 'unknown_training', 'license', 'split',
                                 'duplicate', 'overlap', 'missing', 'hash', 'clip', 'semantics'])
def test_cohort_rejects_fake_eligibility(cohort, case):
    root, cfg, data, put, _, _ = cohort
    lock = copy.deepcopy(data['cohort.json'])
    key = 'manifest'
    if case == 'alias':
        key = 'roster'; data['roster.json'][100]['canonical_song_id'] = data['roster.json'][0]['canonical_song_id']
    elif case in ('pilot', 'pretraining', 'unknown_training'):
        key = 'identity_audit'
        if case == 'pilot':
            next(iter(data['identity.json']['pilot_test'].values()))['canonical_song_id'] = 'canonical100'
        else:
            item = data['identity.json']['pretraining']['uformer']
            item['canonical_song_ids'] = ['canonical100'] if case == 'pretraining' else []
            item['complete'] = case != 'unknown_training'
    elif case == 'license':
        key = 'licenses'; data['licenses.json']['fixture100']['research_use_permitted'] = False
    elif case == 'duplicate':
        data['manifest.json'].append(data['manifest.json'][0])
    elif case == 'missing':
        data['manifest.json'].pop()
    else:
        row = data['manifest.json'][0]
        field, value = {'split': ('split', 'test'), 'overlap': ('start_sample', 0),
                        'hash': ('target_sha256', 'bad'), 'clip': ('samples', 1),
                        'semantics': ('target_semantics', 'raw')}[case]
        row[field] = value
    path = lock[key]['path']
    lock[key] = put(path, data[path])
    cfg['cohort_lock'] = put('cohort.json', lock)
    with pytest.raises(locks.Blocked):
        locks.validate_cohort(root, cfg)


def test_tool_device_provenance_and_pin_checks(cohort, monkeypatch):
    root, cfg, data, put, evidence, common = cohort
    files = {name: 'fixture' for name in ('src/msr_lab/metrics.py', 'src/msr_lab/study_audio.py', 'requirements-v3-gpu.txt')}
    monkeypatch.setattr(locks.subprocess, 'run', lambda *args, **kwargs: type('Result', (), {'returncode': 0})())
    monkeypatch.setattr(locks, 'git', lambda *args: '')
    qa = {'command': 'make test', 'exit_code': 0, 'coverage_percent': 90.1, 'files': files, 'commit': 'fixture'}
    tool = common | {'primary': CONFIG['primary_metric'], 'implemented_secondary': ['snr_db', 'lsd_db'],
                     'not_run': {'bss_eval_sdr': 'unvalidated', 'visqol_audio': 'unvalidated'}, 'files': files,
                     'fixture_validation': {'status': 'passed', 'receipt': put('qa.json', qa)}}
    cfg['metric_tool_lock'] = put('tools.json', tool)
    assert locks.validate_tools(root, cfg) == tool
    pins = json.loads((root / 'configs/artifact_pins.json').read_text())
    (root / 'checkpoints').mkdir()
    checkpoints = {}
    for name in locks.CHECKPOINTS:
        path = root / f'checkpoints/{name}.pth'
        path.write_bytes(b'never loaded synthetic checkpoint')
        checkpoints[name] = evidence | {'path': f'checkpoints/{name}.pth', 'sha256': digest(path),
                                        'revision': pins['uformer_checkpoint_revision' if name.startswith('uformer_') else 'xlance_checkpoint_revision']}
    (root / 'requirements-v3-gpu.txt').write_text('torch==2.8.0\n')
    runtime = {'python': '3.11.0', 'cuda': '12.8', 'driver': ['fixture'], 'gpu': 'fixture', 'platform': 'Linux',
               'packages': {'torch': '2.8.0+cu128'}}
    settings = {'device': 'cuda', 'precision': 'fp32', 'threads': 4, 'deterministic_algorithms': True,
                'tf32': False, 'cudnn_benchmark': False, 'cublas_workspace_config': ':4096:8'}
    device = common | {'runtime': runtime, 'settings': settings, 'checkpoints': checkpoints}
    cfg['device_lock'] = put('device.json', device)
    monkeypatch.setattr(locks, 'git', lambda root, *args: pins[root.name + '_git_commit'] if args[0] == 'rev-parse' else '')
    assert locks.validate_device(root, cfg, runtime) == device
    with pytest.raises(locks.Blocked, match='Runtime'):
        locks.validate_device(root, cfg, runtime | {'gpu': None})
    checkpoints['denoise']['sha256'] = '0' * 64
    cfg['device_lock'] = put('device.json', device)
    with pytest.raises(locks.Blocked, match='Checkpoint bytes'):
        locks.validate_device(root, cfg, runtime)
    tool['not_run'] = {}
    cfg['metric_tool_lock'] = put('tools.json', tool)
    with pytest.raises(locks.Blocked, match='secondary'):
        locks.validate_tools(root, cfg)


def test_protocol_dirty_null_and_design_rejection(repository, monkeypatch):
    with pytest.raises(locks.Blocked, match='null'):
        locks.validate_base(repository, CONFIG, {})
    (repository / 'docs/DATA.md').write_text('dirty fixture')
    with pytest.raises(locks.Blocked, match='clean'):
        locks.validate_base(repository, CONFIG, {})
    commit(repository)
    with pytest.raises(locks.Blocked, match='Design changed'):
        locks.validate_base(repository, CONFIG | {'alpha': .1}, {})
    cfg = copy.deepcopy(CONFIG)
    for key in ('cohort_lock', 'metric_tool_lock', 'device_lock'):
        write_json(repository / f'configs/{key}.json', {'fixture': True})
        cfg[key] = {'path': f'configs/{key}.json', 'sha256': 'fixture'}
    write_json(repository / 'configs/research_v3.json', cfg)
    commit(repository)
    monkeypatch.setattr(locks, 'validate_cohort', lambda *args: ('cohort', ['manifest']))
    monkeypatch.setattr(locks, 'validate_tools', lambda *args: 'tools')
    monkeypatch.setattr(locks, 'validate_device', lambda *args: 'device')
    assert locks.validate_base(repository, cfg, {})['manifest'] == ['manifest']


def test_current_command_fails_closed_without_backend(repository, monkeypatch):
    monkeypatch.setattr(audio, 'Backend', lambda: pytest.fail('Must not construct backend'))
    monkeypatch.setattr(audio, 'read_clip', lambda *args: pytest.fail('Must not access any audio'))
    assert study.main(['confirm', '--out', 'results/v3/blocked']) == 2
    record = json.loads(Path('results/v3/blocked/run.json').read_text())
    assert record['status'] == 'failed' and record['test_consumed'] is False
    assert not list(Path('results/v3').glob('receipt-*'))
    assert study.main(['preflight', '--out', 'results/v3/readiness']) == 2
    monkeypatch.setattr(study, 'runtime_snapshot', lambda: {'gpu': None, 'scope': 'CPU fixture'})
    assert study.main(['runtime', '--out', 'results/v3/runtime']) == 0
    assert study.main(['confirm', '--out', 'elsewhere']) == 2


def locked_config():
    return CONFIG | {key: {'path': 'fixture/' + key, 'sha256': locks.fingerprint(key)}
                     for key in study.LOCK_KEYS_FOR_RECEIPT} | {'N_power': 50}


def test_receipt_survives_failure_and_out_change_prevents_second_access(repository, monkeypatch):
    cfg = locked_config()
    write_json(Path('configs/research_v3.json'), cfg)
    monkeypatch.setattr(study, 'configure_device', lambda: None)
    monkeypatch.setattr(study, 'runtime_snapshot', lambda: {'gpu': 'CPU FIXTURE; not hardware evidence'})
    monkeypatch.setattr(study, 'validate_base', lambda *args: {'manifest': [], 'tools': {'not_run': {}}})
    monkeypatch.setattr(study, 'validate_selection', lambda *args: {'gates': {}})
    accesses = []
    def fail_after_receipt():
        receipt = list(Path('results/v3').glob('receipt-*/run.json'))
        assert len(receipt) == 1 and json.loads(receipt[0].read_text())['status'] == 'consumed_before_test_access'
        accesses.append('backend constructed only after durable claim')
        raise ValueError('Synthetic failure before model or test read')
    monkeypatch.setattr(audio, 'Backend', fail_after_receipt)
    assert study.main(['confirm', '--out', 'results/v3/first']) == 2
    receipt = next(Path('results/v3').glob('receipt-*/run.json')).read_bytes()
    assert study.main(['confirm', '--out', 'results/v3/second']) == 2
    # Relocating lock paths/changing display status cannot evade scientific identity.
    cfg['status'] = 'cosmetic status change'
    cfg['gate_lock']['path'] = 'another-gate-path'
    write_json(Path('configs/research_v3.json'), cfg)
    assert study.main(['confirm', '--out', 'results/v3/third']) == 2
    assert len(accesses) == 1
    assert next(Path('results/v3').glob('receipt-*/run.json')).read_bytes() == receipt
    assert json.loads(Path('results/v3/first/run.json').read_text())['test_consumed'] is True


def test_offline_checkpoint_and_portable_gate(tmp_path):
    store = ModelStore(offline=True)
    path = tmp_path / 'fake.pth'
    with pytest.raises(FileNotFoundError, match='Offline'):
        store.checkpoint('https://example.invalid/never', path)
    path.write_bytes(b'fixture')
    assert store.checkpoint('https://example.invalid/never', path) == path
    from msr_lab.gate import _fit, predict
    x = np.random.default_rng(3).normal(size=(40, 5))
    labels, songs = x[:, 2] > 0, np.array([str(i) for i in range(40)])
    for kind in ('logistic', 'tree'):
        candidate = {'kind': kind, 'value': 1, 'models': _fit(kind, 1, x, labels, songs, CONFIG['seeds'])}
        np.testing.assert_array_equal(selection.apply_gate(selection.portable(candidate), x), predict(candidate, x))
    for candidate in ({'kind': 'base', 'value': None}, {'kind': 'rule', 'value': 1},
                      {'kind': 'logistic', 'value': 1, 'models': [1.]}):
        np.testing.assert_array_equal(selection.apply_gate(selection.portable(candidate), x), predict(candidate, x))


def test_wpe_and_synthetic_observation_graphs(tmp_path, monkeypatch):
    import soundfile as sf
    x = np.random.default_rng(3).normal(0, .1, size=(2, 16384)).astype(np.float32)
    y = audio.wpe(x)
    assert y.shape == x.shape and np.isfinite(y).all()
    np.testing.assert_array_equal(y, audio.wpe(x))
    sf.write(tmp_path / 'mixture.wav', x.T, 44100, subtype='FLOAT')
    sf.write(tmp_path / 'target.wav', (x * .5).T, 44100, subtype='FLOAT')
    row = dict(song_id='fixture', clip_id='fixture:0', stem='vocals', split='validation',
               start_sample=0, samples=x.shape[-1], mixture='mixture.wav', target='target.wav',
               mixture_sha256=digest(tmp_path / 'mixture.wav'), target_sha256=digest(tmp_path / 'target.wav'))
    cfg = CONFIG | {'snr_db': [], 'seeds': [203], 'separators': ['xlance']}
    calls = []
    def backend(op, value, model, stem):
        calls.append(op)
        return value * {'S': .5, 'D': .9, 'W': .8}[op]
    dev = list(audio.observations(tmp_path, [row, row | {'split': 'test'}], cfg, backend))
    assert len(dev) == 1 and len(dev[0]['scores']) == 10 and dev[0]['split'] == 'validation'
    gates = {'xlance/vocals': {'winner': {'kind': 'base', 'value': None}}}
    test = list(audio.observations(tmp_path, [row | {'split': 'test'}], cfg, backend, test=True, gates=gates))
    assert set(test[0]['scores']) == {'base', 'always', 'gate', 'oracle'}
    assert test[0]['scores']['gate'] == test[0]['scores']['base']
    assert test[0]['degradation']['seed'] == 203 and test[0]['missingness'] is None
    study_outputs.observation_tables(tmp_path, test)
    assert 'oracle' in (tmp_path / 'scores.csv').read_text()
    with pytest.raises(locks.Blocked, match='hash'):
        audio.read_clip(tmp_path, row | {'target_sha256': '0' * 64}, 'target', {})
    sf.write(tmp_path / 'target.wav', np.zeros_like(x).T, 44100, subtype='FLOAT')
    silent = row | {'target_sha256': digest(tmp_path / 'target.wav')}
    assert list(audio.observations(tmp_path, [silent], cfg, backend))[0]['missingness'] == 'inactive_target'
    # Exercise initialization and routing without constructing/loading a model.
    class FakeStore:
        def __init__(self, audio_config):
            self.audio_config = audio_config

        def run(self, name, value):
            return name
    monkeypatch.setattr(audio, 'ModelStore', FakeStore)
    adapter = audio.Backend({'wpe_taps': 7})
    assert adapter.audio_config['wpe_taps'] == 7
    assert adapter.store.audio_config is adapter.audio_config
    for op, model, stem, name in [('D', 'xlance', 'bass', 'denoise'), ('S', 'uformer', 'bass', 'uformer_bass'),
                                 ('S', 'xlance', 'vocals', 'vox_mss')]:
        assert adapter(op, x, model, stem) == name
    def fake_wpe(value, audio_config):
        assert value is x
        assert audio_config is adapter.audio_config
        return 'fixture-wpe'
    monkeypatch.setattr(audio, 'wpe', fake_wpe)
    assert adapter('W', x, 'xlance', 'vocals') == 'fixture-wpe'


@pytest.fixture
def development_fixture():
    # Reduced repeat/grid counts are injected into pure functions, never CLI or
    # production protocol. These numbers are exclusively software fixtures.
    cfg = CONFIG | {'snr_db': [], 'power_repeats': 100, 'power_n_grid': [50, 75],
                    'bootstrap_repeats': 100, 'logistic_C': [.1], 'tree_max_depth': [1]}
    manifest, rows = [], []
    for i in range(30):
        for stem in cfg['stems']:
            row = dict(song_id=f'fixture{i}', clip_id=f'fixture{i}:0', stem=stem,
                       split='validation' if i < 10 else 'train')
            manifest.append(row)
            for model in cfg['separators']:
                for seed in cfg['seeds']:
                    scores = {graph: {'si_sdr_db': 1. if graph == 'base' else 2., 'active': True}
                              for graph in cfg['graphs']}
                    rows.append(row | {'model': model, 'seed': seed, 'condition': 'clean',
                                       'features': [0., 0., .5, .2, .5], 'scores': scores, 'missingness': None})
    return cfg, manifest, rows


def test_all_endpoint_power_oof_and_missingness(development_fixture, monkeypatch, tmp_path):
    cfg, manifest, rows = development_fixture
    result = selection.select_and_power(rows, manifest, cfg)
    assert result['N_power'] == 50 and len(result['power_curves']) == 16
    assert all(len(curves) == 6 for curves in result['power_curves'].values())
    assert all(len(value['song_deltas']) == 10 for value in result['validation_endpoints'].values())
    assert all(g['winner'] == {'kind': 'rule', 'value': 0} for g in result['gates'].values())
    assert {v['null_db'] for v in result['validation_endpoints'].values()} == {0., .5}
    with pytest.raises(locks.Blocked, match='test'):
        selection.select_and_power([rows[0] | {'split': 'test'}], manifest, cfg)
    # Do not cap failed power at the largest grid size.
    monkeypatch.setattr(selection, 'power_curve', lambda *args: [{'n_songs': 50, 'wilson_lower_95': .79}])
    failed = selection.select_and_power(rows, manifest, cfg)
    assert failed['N_power'] is None and '>500' in failed['power_status']
    test_rows = [r | {'split': 'test', 'scores': r['scores'] | {'gate': r['scores']['always']}} for r in rows]
    test_manifest = [r | {'split': 'test'} for r in manifest]
    underpowered = selection.summarize_test(test_rows, test_manifest, cfg | {'N_power': 50})
    assert underpowered['family'] is None and underpowered['status'] == 'BLOCKED_after_test_consumption'
    # Small independent-song fixture solely exercises analysis wiring.
    result = selection.summarize_test(test_rows, test_manifest, cfg | {'N_power': 2, 'test_min_songs': 2})
    assert result['status'] == 'analyzed' and all(len(f) == 16 for f in result['family'].values())
    study_outputs.analysis_tables(tmp_path, result)
    import csv
    family = list(csv.DictReader((tmp_path / 'family16.csv').open()))
    assert len(family) == 48
    loo = list(csv.DictReader((tmp_path / 'leave_one_song_out.csv').open()))
    assert len(loo) == 480 and float(loo[0]['mean_delta_db']) == 1.
    test_rows[0]['scores']['base'] = {'si_sdr_db': None, 'active': False}
    endpoints, exclusions = selection.endpoint_deltas(test_rows, test_manifest, cfg, splits={'test'})
    assert len(endpoints['xlance/vocals/always_minus_base_zero']['song_deltas']) == 29
    assert exclusions['xlance/vocals/always_minus_base_zero'][0]['inactive_or_invalid_cells'] == 1


def test_development_bundle_rejects_test_dirty_stale_and_incomplete(repository, development_fixture):
    cfg, manifest, rows = development_fixture
    cfg |= {key: {'path': 'fixture', 'sha256': 'fixture'} for key in
            ('cohort_lock', 'metric_tool_lock', 'device_lock')}
    write_json(Path('configs/research_v3.json'), cfg)
    commit(repository)
    Path('results/v3/dev').mkdir(parents=True)
    run = {'kind': 'v3_development', 'status': 'completed', 'test_consumed': False,
           'working_tree_dirty': False, 'design_sha256': locks.fingerprint(locks.design(cfg)),
           'locks': {k: cfg[k] for k in ('cohort_lock', 'metric_tool_lock', 'device_lock')},
           'commit': locks.git(repository, 'rev-parse', 'HEAD')}
    def bundle(value, observations):
        write_json(Path('results/v3/dev/run.json'), value)
        Path('results/v3/dev/observations.jsonl').write_text(''.join(json.dumps(r) + '\n' for r in observations))
        write_json(Path('results/v3/dev/development.json'), {
            'run': study.file_ref(Path('results/v3/dev/run.json')),
            'observations': study.file_ref(Path('results/v3/dev/observations.jsonl'))})
        commit(repository)
        return study.file_ref(Path('results/v3/dev/development.json'))
    ref = bundle(run, rows)
    assert selection.development_rows(repository, ref, manifest, cfg) == rows
    for record, data in [(run | {'test_consumed': True}, rows), (run | {'working_tree_dirty': True}, rows),
                         (run | {'commit': '0' * 40}, rows),
                         (run, rows[:-1]), (run, [rows[0] | {'split': 'test'}] + rows[1:])]:
        ref = bundle(record, data)
        with pytest.raises(locks.Blocked):
            selection.development_rows(repository, ref, manifest, cfg)


def test_gate_lock_replays_and_rejects_changed_power(repository, development_fixture, monkeypatch):
    cfg, manifest, rows = development_fixture
    result = selection.select_and_power(rows, manifest, cfg)
    lock = {'design_sha256': locks.fingerprint(locks.design(cfg)), 'development': {'fixture': True}, 'selection': result}
    monkeypatch.setattr(selection, 'reference', lambda *args: lock)
    monkeypatch.setattr(selection, 'development_rows', lambda *args: rows)
    cfg |= {'gate_lock': {'fixture': True}, 'N_power': 50}
    test_manifest = manifest + [dict(song_id=f'test-fixture{i}', clip_id=f'test-fixture{i}:0',
                                     split='test', stem=stem) for i in range(50) for stem in cfg['stems']]
    context = {'manifest': test_manifest}
    assert selection.validate_selection(repository, cfg, context) == result
    lock['selection']['N_power'] = 75
    with pytest.raises(locks.Blocked, match='reconstruction'):
        selection.validate_selection(repository, cfg, context)
    lock['selection']['N_power'] = 50
    with pytest.raises(locks.Blocked, match='underpowered'):
        selection.validate_selection(repository, cfg, {'manifest': manifest})


def test_stage_wiring_uses_new_path_and_exports_receipts(repository, monkeypatch):
    cfg = locked_config()
    write_json(Path('configs/research_v3.json'), cfg)
    monkeypatch.setattr(study, 'configure_device', lambda: None)
    monkeypatch.setattr(study, 'runtime_snapshot', lambda: {'scope': 'CPU fixture'})
    context = {'manifest': [], 'tools': {'not_run': {'bss_eval_sdr': 'fixture', 'visqol_audio': 'fixture'}}}
    monkeypatch.setattr(study, 'validate_base', lambda *args: context)
    monkeypatch.setattr(audio, 'Backend', lambda: None)
    monkeypatch.setattr(audio, 'observations', lambda *args, **kwargs: iter([{'scope': 'CPU fixture'}]))
    selected = {'gates': {}, 'N_power': 50}
    monkeypatch.setattr(study, 'validate_selection', lambda *args: selected)
    monkeypatch.setattr(study, 'development_rows', lambda *args: [])
    monkeypatch.setattr(study, 'select_and_power', lambda *args: selected)
    monkeypatch.setattr(study, 'summarize_test', lambda *args: {'status': 'analyzed', 'scope': 'CPU fixture'})
    monkeypatch.setattr(study, 'observation_tables', lambda *args: None)
    monkeypatch.setattr(study, 'power_table', lambda *args: None)
    monkeypatch.setattr(study, 'analysis_tables', lambda *args: None)
    assert study.main(['develop', '--out', 'results/v3/development']) == 0
    dev = json.loads(Path('results/v3/development/run.json').read_text())
    assert dev['test_consumed'] is False and dev['kind'] == 'v3_development'
    bundle = Path('results/v3/development/development.json')
    assert study.main(['lock', '--out', 'results/v3/selection', '--development', str(bundle)]) == 0
    assert json.loads(Path('results/v3/selection/gate-lock.json').read_text())['selection']['N_power'] == 50
    assert study.main(['confirm', '--out', 'results/v3/test']) == 0
    assert json.loads(Path('results/v3/test/run.json').read_text())['test_consumed'] is True
    assert json.loads(Path('results/v3/test/analysis.json').read_text())['scope'] == 'CPU fixture'


def test_readiness_runtime_and_deterministic_settings(monkeypatch):
    cfg = locked_config()
    monkeypatch.setattr(study, 'runtime_snapshot', lambda: {'scope': 'CPU fixture'})
    def fail(*args):
        raise locks.Blocked('Synthetic provenance rejection')
    monkeypatch.setattr(study, 'validate_base', fail)
    assert study.readiness(ROOT, cfg)['checks'][-1]['status'] == 'BLOCKED'
    # No CUDA allocation; torch's deterministic flags are host-side settings.
    study.configure_device()
    import torch
    assert torch.are_deterministic_algorithms_enabled() and not torch.backends.cudnn.benchmark
    runtime = locks.runtime_snapshot()
    assert runtime['python'] and 'numpy' in runtime['packages']


def test_actual_development_bundle_reaches_lock_without_session_state(repository, development_fixture, monkeypatch):
    """Real bundle/commit/selection path; only CUDA/audio replaced by CPU fixtures."""
    cfg, manifest, rows = development_fixture
    cfg |= {k: {'path': 'fixture/' + k, 'sha256': locks.fingerprint(k)} for k in
            ('cohort_lock', 'metric_tool_lock', 'device_lock')}
    write_json(Path('configs/research_v3.json'), cfg)
    commit(repository)
    monkeypatch.setattr(study, 'configure_device', lambda: None)
    monkeypatch.setattr(study, 'runtime_snapshot', lambda: {'scope': 'CPU fixture'})
    monkeypatch.setattr(study, 'validate_base', lambda *args: {'manifest': manifest})
    monkeypatch.setattr(audio, 'Backend', lambda: None)
    monkeypatch.setattr(audio, 'observations', lambda *args, **kwargs: iter(rows))
    assert study.main(['develop', '--out', 'results/v3/dev']) == 0
    commit(repository)
    # No selection/bundle validator mocks: the CLI-produced metadata must work.
    assert study.main(['lock', '--out', 'results/v3/locks', '--development',
                       'results/v3/dev/development.json']) == 0
    result = json.loads(Path('results/v3/locks/gate-lock.json').read_text())
    assert result['selection']['N_power'] == 50
    assert not list(Path('results/v3').glob('receipt-*'))


def test_crash_before_receipt_write_still_consumes_attempt(repository):
    cfg = locked_config()
    directory = study.claim_test(repository, cfg, 'results/v3/first')
    # Model an interrupted claim that created only the exclusive directory.
    (directory / 'run.json').unlink()
    with pytest.raises(FileExistsError):
        study.claim_test(repository, cfg, 'results/v3/another-output')


def test_non_null_placeholder_locks_do_not_open_test(repository, monkeypatch):
    cfg = locked_config()
    write_json(Path('configs/research_v3.json'), cfg)
    commit(repository)
    monkeypatch.setattr(study, 'configure_device', lambda: None)
    monkeypatch.setattr(study, 'runtime_snapshot', lambda: {})
    monkeypatch.setattr(audio, 'Backend', lambda: pytest.fail('Placeholders must not open backend'))
    assert study.main(['confirm', '--out', 'results/v3/placeholder']) == 2
    assert not list(Path('results/v3').glob('receipt-*'))
