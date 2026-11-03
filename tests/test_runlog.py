import ast
import csv
import importlib.util
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import pytest

from msr_lab.runlog import (DEFAULT_CONFIG, REGISTRY_FIELDS, RunLog, append_registry,
                           config_hash, flatten, recover_killed, resolve_config)

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def repo(tmp_path):
    subprocess.run(['git', 'init', '-q', str(tmp_path)], check=True)
    (tmp_path/'manifest.json').write_text('{"songs":["s1"]}')
    subprocess.run(['git', '-C', str(tmp_path), 'add', 'manifest.json'], check=True)
    subprocess.run(['git', '-C', str(tmp_path), '-c', 'user.name=Fixture', '-c',
                    'user.email=fixture@example.invalid', 'commit', '-qm', 'fixture'], check=True)
    return tmp_path


def run(repo, config=None, **kwargs):
    return RunLog(repo, config, manifest=repo/'manifest.json', allow_dirty=True,
                  dirty_reason='pytest isolated fixture output', **kwargs)


def summary(log):
    log.set_summary(primary_metric='fixture_mse', primary_value=0.25, ci95=[0.2, 0.3],
                    aggregation='fixture', n_songs=1)


def rows(repo):
    with (repo/'results/v4/registry.csv').open(newline='') as handle:
        return list(csv.DictReader(handle))


def test_fixture_creates_complete_record(repo):
    with run(repo) as log:
        log.step(step=1, epoch=0, train_loss=0.2, val_metric=0.3, learning_rate=1e-4,
                 grad_norm=0.4, gpu_memory_bytes=0)
        log.item(song_id='s1', clip_id='c1', stem='fixture', condition='clean',
                 method='fixture', duration_seconds=2, processing_seconds=0.1,
                 metrics={'mse': 0.25}, intermediates={'guard': False, 'alpha': 1})
        log.event('gate', parameters={'threshold': 0.5}, values={'feature': 0.2})
        summary(log)
    assert {'run.json', 'summary.json', 'metrics_step.csv', 'per_item.csv',
            'intermediates.jsonl', 'data_manifest.json', 'registry_receipt.json'} <= {p.name for p in log.path.iterdir()}
    assert rows(repo)[0]['status'] == 'ok'
    with (log.path/'per_item.csv').open() as handle:
        assert float(next(csv.DictReader(handle))['rtf']) == 0.05


def test_registry_is_byte_append_only(repo):
    with run(repo) as first:
        summary(first)
    before = (repo/'results/v4/registry.csv').read_bytes()
    with run(repo) as second:
        summary(second)
    after = (repo/'results/v4/registry.csv').read_bytes()
    assert after.startswith(before) and len(rows(repo)) == 2
    assert first.run_id != second.run_id
    assert rows(repo)[0]['config_hash'] == rows(repo)[1]['config_hash']


def test_failed_run_is_registered_and_preserves_traceback(repo):
    with pytest.raises(RuntimeError, match='intentional'):
        with run(repo) as log:
            raise RuntimeError('intentional failure')
    assert rows(repo)[0]['status'] == 'failed'
    assert 'intentional failure' in json.loads((log.path/'summary.json').read_text())['traceback']


def test_every_config_leaf_has_dedicated_registry_column(repo):
    with run(repo) as log:
        summary(log)
    row = rows(repo)[0]
    assert set(row) == set(REGISTRY_FIELDS)
    for key, value in flatten(log.config).items():
        assert json.loads(row['cfg.'+key]) == value


def test_hash_stable_for_order_and_defaults():
    assert config_hash(resolve_config()) == config_hash(resolve_config(json.loads(json.dumps(DEFAULT_CONFIG))))
    assert config_hash({'b': 2, 'a': 1}) == config_hash({'a': 1, 'b': 2})
    assert config_hash(resolve_config({'training': {'learning_rate': 0.1}})) != config_hash(resolve_config())


def test_unknown_config_key_and_nonfinite_rejected():
    with pytest.raises(ValueError, match='Undeclared'):
        resolve_config({'audio': {'hidden_knob': 3}})
    with pytest.raises(ValueError):
        resolve_config({'training': {'learning_rate': float('nan')}})


def test_dirty_tree_refusal_also_has_failed_registry_row(repo):
    (repo/'dirty.txt').write_text('dirty')
    with pytest.raises(RuntimeError, match='Dirty tree refused'):
        with RunLog(repo, manifest=repo/'manifest.json'):
            pass
    assert rows(repo)[0]['status'] == 'failed'


def test_allow_dirty_requires_reason(repo):
    with pytest.raises(ValueError, match='requires a reason'):
        with RunLog(repo, manifest=repo/'manifest.json', allow_dirty=True):
            pass
    assert rows(repo)[0]['status'] == 'failed'


def test_missing_summary_cannot_succeed(repo):
    with pytest.raises(ValueError, match='explicit summary'):
        with run(repo):
            pass
    assert rows(repo)[0]['status'] == 'failed'


def test_interrupt_is_killed(repo):
    with pytest.raises(KeyboardInterrupt):
        with run(repo):
            raise KeyboardInterrupt()
    assert rows(repo)[0]['status'] == 'killed'


def test_real_run_requires_checkpoint_identity(repo):
    with pytest.raises(ValueError, match='immutable checkpoint'):
        with run(repo, purpose='baseline'):
            pass
    assert rows(repo)[0]['status'] == 'failed'


def test_concurrent_registry_appends(repo):
    root = repo/'registry'
    root.mkdir()
    def append(i):
        row = dict.fromkeys(REGISTRY_FIELDS, '')
        row.update(run_id=f'fixture-{i}', config_hash=str(i), status='ok')
        append_registry(root, row)
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(append, range(12)))
    with (root/'registry.csv').open() as handle:
        assert len(list(csv.DictReader(handle))) == 12


def test_header_mismatch_does_not_overwrite(repo):
    root = repo/'registry'
    root.mkdir()
    path = root/'registry.csv'
    path.write_text('old,header\nkeep,me\n')
    before = path.read_bytes()
    with pytest.raises(ValueError, match='schema mismatch'):
        append_registry(root, dict.fromkeys(REGISTRY_FIELDS, ''))
    assert path.read_bytes() == before


def test_recall_and_query_integrity(repo):
    spec = importlib.util.spec_from_file_location('v4_recall', ROOT/'tools/recall.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with run(repo) as log:
        summary(log)
    root = repo/'results/v4'
    selected = module.select_rows(root, query='model==identity_fixture & seed==203')
    assert module.recall(root, selected)[0]['summary']['primary_value'] == 0.25
    with pytest.raises(ValueError):
        module.select_rows(root, query='__import__(os)')
    meta = json.loads((log.path/'run.json').read_text())
    meta['config']['audio']['wpe_taps'] += 1
    (log.path/'run.json').write_text(json.dumps(meta))
    with pytest.raises(ValueError, match='integrity'):
        module.recall(root, selected)


@pytest.mark.parametrize('sig', [signal.SIGTERM, signal.SIGKILL])
def test_process_interruption_and_recovery(repo, sig):
    code = '''import sys,time
from pathlib import Path
from msr_lab.runlog import RunLog
root=Path(sys.argv[1])
with RunLog(root,manifest=root/'manifest.json',allow_dirty=True,dirty_reason='signal test') as run:
    (root/'ready').write_text(run.run_id)
    time.sleep(20)
'''
    child = subprocess.Popen([sys.executable, '-c', code, str(repo)],
                             env=os.environ | {'PYTHONPATH': str(ROOT/'src')},
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        deadline = time.monotonic()+10
        while not (repo/'ready').exists() and time.monotonic() < deadline:
            time.sleep(0.02)
        assert (repo/'ready').exists()
        child.send_signal(sig)
        child.communicate(timeout=5)
        recover_killed(repo/'results/v4')
        assert len(rows(repo)) == 1 and rows(repo)[0]['status'] == 'killed'
        recover_killed(repo/'results/v4')
        assert len(rows(repo)) == 1
    finally:
        if child.poll() is None:
            child.kill()
            child.communicate()


# Shape indices, mathematical identities, and dB conversion are not tunable.
# Every exception is explicit: no blanket exemption for a model/restoration file.
HYPERPARAMETER_NAMES = {
    'chunk', 'hop', 'chunk_seconds', 'overlap', 'cache_size', 'taps', 'delay',
    'iterations', 'psd_context', 'size', 'shift', 'window', 'statistics_mode',
    'amp', 'offline', 'guard_drop_db', 'alpha_blend', 'gate_threshold',
    'learning_rate', 'batch_size', 'steps', 'denoise_strength', 'drop',
}
WHITELIST = {
    ('overlap_add', 'hop', 'max(1, int(chunk * (1 - cfg[\'overlap\'])))'): 'One-sample minimum hop is a validity bound, not a search choice',
}
NUMERICAL_INVARIANTS = {
    0: 'Axis/index origin, zero padding, and finite/positive validity checks',
    1: 'Unit stride, index offset, minimum one-sample bound, and overlap complement',
    2: 'Stereo/complex shape, half-window context, squared amplitude; named hparams still checked',
    20: 'Mathematical amplitude-ratio to dB conversion in guard, not the guard threshold',
}


def hardcoded_hparams(source):
    tree = ast.parse(source)
    violations = []
    def literal(node):
        return isinstance(node, ast.Constant) and node.value is not None
    for function in ast.walk(tree):
        if not isinstance(function, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        args = function.args.args
        for arg, default in zip(args[-len(function.args.defaults):], function.args.defaults):
            if arg.arg in HYPERPARAMETER_NAMES and literal(default):
                violations.append((function.name, arg.arg, ast.unparse(default)))
        for node in ast.walk(function):
            if isinstance(node, ast.Constant) and type(node.value) in (int, float):
                if node.value not in NUMERICAL_INVARIANTS:
                    violations.append((function.name, 'numeric literal', repr(node.value)))
            if isinstance(node, ast.keyword) and node.arg in HYPERPARAMETER_NAMES and literal(node.value):
                violations.append((function.name, node.arg, ast.unparse(node.value)))
            if isinstance(node, ast.Assign) and literal(node.value):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id in HYPERPARAMETER_NAMES:
                        violations.append((function.name, target.id, ast.unparse(node.value)))
            if isinstance(node, ast.Compare) and isinstance(node.left, ast.Name) and node.left.id == 'drop':
                if any(literal(value) for value in node.comparators):
                    violations.append((function.name, 'drop', ast.unparse(node)))
    return [v for v in violations if v not in WHITELIST]


def test_no_hidden_hyperparameters_in_model_restoration_functions():
    for filename in ['models.py', 'study_audio.py']:
        assert hardcoded_hparams((ROOT/'src/msr_lab'/filename).read_text()) == []


def test_scanner_detects_regression():
    assert hardcoded_hparams('def restore(x):\n return model(x,taps=10,delay=3,iterations=3)')
    assert hardcoded_hparams('def restore(x,chunk_seconds=5):\n return x')
    assert hardcoded_hparams('def guard(drop):\n return drop > 10')
