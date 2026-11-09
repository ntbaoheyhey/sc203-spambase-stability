"""Official validation identities, committed reading gate and immutable policy."""
import copy
from pathlib import Path
import subprocess

from common import OUT, artifact, read, stop
from b1_official_plan import require_execution_plan, committed_json
from b1_authorized_protocol import require_execution_gates

ROOT = OUT / 'b1-official-validation'
LOCAL = OUT / 'local-only/b1-official-validation'
MODULES = ('b1_val_protocol', 'b1_val_controller', 'b1_val_worker',
    'b1_val_provider', 'b1_val_remote', 'b1_val_memory', 'b1_val_score_cache',
    'b1_val_runner', 'b1_val_trial_journal', 'b1_val_budgeted_journal',
    'b1_val_budget', 'b1_val_importance', 'b1_selection_cv',
    'b1_selection_transform', 'b1_transfer', 'b1_execution', 'b1_frozen_test',
    'lossless_float_archive', 'pq_baseline_audit', 'upstream_runtime',
    'target_guard', 'b1_authorized_protocol', 'b1_official_plan', 'b1_val_extension', 'common')
_plan = None
_pins = None


def require_plan():
    global _plan, _pins
    stop()
    gates = require_execution_gates()
    if _plan is None:
        value = require_execution_plan('validation')
        from b1_val_extension import extend
        value = extend(value)
        research, rp = committed_json(OUT/'research-final/result.json')
        if (research['status'] != 'READING_REQUIREMENTS_PASS' or
                research['new_count'] < 15 or research['recent_first_preprint_count'] < 8):
            raise RuntimeError('Committed reading requirement is incomplete')
        paths = ['docs/v16/LIT_REVIEW_v16.md',
            'docs/v16/NOVELTY_AND_DIRECTION_DECISION.md',
            'docs/v16/WS5_PROSPECTIVE_SELECTION.md',
            'docs/v16/WS5_STREAMING_RETENTION.md',
            'docs/v16/WS5_VALIDATION_COVERAGE_EXTENSION.md']
        pins = [rp] + value['manifests']
        for path in paths:
            raw = Path(path).read_bytes()
            if (raw != subprocess.check_output(['git','show','HEAD:'+path]) or
                    raw != subprocess.check_output(['git','show',':'+path])):
                raise RuntimeError('Selection policy/research must be committed')
            pins.append(artifact(path))
        _plan, _pins = value, pins
    if _plan['gates'] != gates or any(artifact(p['path']) != p for p in _pins):
        raise RuntimeError('Official validation policy or gate evidence changed')
    return copy.deepcopy(_plan)


def verify_rows(rows, pins, complete=False):
    plan = require_plan()
    expected = {r['sample_id']: r for r in plan['selection_rows']}
    ids = [r.get('sample_id') for r in rows]
    if (not ids or len(set(ids)) != len(ids) or
            any(r != expected.get(r.get('sample_id')) for r in rows) or
            (complete and rows != plan['selection_rows'])):
        raise ValueError('Original official-val rows required; test/aliases forbidden')
    if pins != {sid: plan['input_pins'][sid] for sid in ids}:
        raise ValueError('Original official-val waveform hashes required')


def committed_sources():
    result = []
    for module in MODULES:
        path = 'scripts/v16/'+module+'.py'
        raw = Path(path).read_bytes()
        if (raw != subprocess.check_output(['git','show','HEAD:'+path]) or
                raw != subprocess.check_output(['git','show',':'+path])):
            raise RuntimeError('Uncommitted official validation source: '+path)
        result.append(artifact(path))
    return result


def verify_sources(sources):
    require_plan()
    if any(artifact(p['path']) != p for p in sources):
        raise RuntimeError('Official validation implementation changed')
