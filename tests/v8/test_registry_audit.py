import importlib.util
from pathlib import Path

import pytest


def module():
    spec = importlib.util.spec_from_file_location('audit_registry_test', 'scripts/v8/audit_registry.py')
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def test_registry_requires_exact_coverage_and_unique_keys():
    m = module()
    manifest = [{'id': 'a'}, {'id': 'b'}]
    rows = [{'key': ['R2', role, row['id']]} for row in manifest for role in m.ROLES]
    m.check_keys(rows, manifest)
    with pytest.raises(AssertionError, match='Duplicate'):
        m.check_keys(rows + [rows[0]], manifest)
    with pytest.raises(AssertionError, match='Missing'):
        m.check_keys(rows[:-1], manifest)
    with pytest.raises(AssertionError, match='Missing'):
        m.check_keys(rows[:-1] + [{'key': ['R2', 'target', 'unexpected']}], manifest)


def test_evidence_paths_cannot_escape_output(tmp_path, monkeypatch):
    m = module()
    monkeypatch.chdir(tmp_path)
    root = Path('outputs/current')
    root.mkdir(parents=True)
    assert m.safe_path(root / 'ok.json', root) == root / 'ok.json'
    for path in (root / '../outside', tmp_path / root / 'absolute', Path('outputs/other')):
        with pytest.raises(ValueError):
            m.safe_path(path, root)
    (root / 'escape').symlink_to(tmp_path)
    with pytest.raises(ValueError):
        m.safe_path(root / 'escape/file', root)


def test_missing_stage_cannot_be_audited_as_clean(tmp_path, monkeypatch):
    m = module()
    monkeypatch.chdir(tmp_path)
    with pytest.raises(FileNotFoundError):
        m.audit(Path('outputs/empty'))
    Path('STOP').touch()
    with pytest.raises(AssertionError, match='STOP'):
        m.audit(Path('outputs/empty'))


def test_complete_fixture_audits_then_detects_changed_artifact(tmp_path, monkeypatch):
    from sonic_refine.common import read_jsonl, sha, write_json, write_jsonl
    m = module()
    monkeypatch.chdir(tmp_path)
    out = Path('outputs/test')
    out.mkdir(parents=True)
    manifest = [{'id': str(i), 'source_id': str(i), 'specifics': []} for i in range(474)]
    write_jsonl(out / 'r2-manifest.jsonl', manifest)
    selected = [str(i) for i in range(0, 474, 20)]
    write_json(out / 'r2-replay-selection.json', {'ids': selected})
    for name in ('r1-lock.json', 'audio-adapter-lock.json', 'r2-analysis-code-lock.json'):
        write_json(out / name, {'files': {}})
    registry = []
    for index in (1, 2):
        parent = out / f'r2-s{index}'
        evidence = parent / 'evidence'
        rows = manifest[(index - 1) * 237:index * 237]
        config = {'test_fixture': True}
        write_json(evidence / 'spec.json', {'rows': rows, 'config': config, 'identity_sha256': 'fixture'})
        write_json(evidence / 'completion.json', {'n': 237})
        write_json(evidence / 'session.json', {'test_fixture': True})
        replay_path = parent / 'cpu-evidence/replay.json'
        ids = set(selected) & {r['id'] for r in rows}
        write_json(replay_path, {'status': 'verified', 'failures': [], 'n_sources': len(ids),
                   'spec_sha256': sha(evidence / 'spec.json'),
                   'selection_sha256': sha(out / 'r2-replay-selection.json'),
                   'checks': [{'id': i, 'ok': True, 'abs_error': 0, 'tolerance': 1e-7} for i in sorted(ids)]})
        write_json(parent / 'cpu-replay/collection.json', {'evidence': str(replay_path.parent)})
        write_json(parent / 'fad-independent.json', {'status': 'verified',
                   'checks': [{'ok': True, 'primary': 0., 'independent': 0.} for _ in range(6)]})
        for row in rows:
            inference = evidence / 'baseline' / row['id'] / 'receipt.json'
            write_json(inference, {'test_fixture': True})
            for role in m.ROLES:
                metric = evidence / 'metrics' / role / (row['id'] + '.json')
                write_json(metric, {'id': row['id'], 'role': role, 'identity_sha256': 'fixture',
                                   'metrics': {'attributes': {}}})
                registry.append({'key': ['R2', role, row['id']], 'row': row, 'config': config,
                                 'generation_seed': 0, 'status': 'verified',
                                 'metric_receipt': str(metric), 'metric_receipt_sha256': sha(metric),
                                 'inference_receipt': str(inference), 'inference_receipt_sha256': sha(inference),
                                 'spec_sha256': sha(evidence / 'spec.json'), 'cpu_replay_sha256': sha(replay_path)})
        artifacts = {str(p.relative_to(evidence)): {'sha256': sha(p), 'bytes': p.stat().st_size}
                     for p in evidence.rglob('*') if p.is_file()}
        write_json(evidence / 'artifact-manifest.json', {'files': artifacts})
        write_json(parent / 'collection.json', {'evidence': str(evidence),
                   'session_sha256': sha(evidence / 'session.json'),
                   'artifact_manifest_sha256': sha(evidence / 'artifact-manifest.json')})
        write_json(parent / 'verification.json', {'status': 'verified', 'cpu_sources': len(ids),
                   'cpu_replay_sha256': sha(replay_path), 'spec_sha256': sha(evidence / 'spec.json'),
                   'fad_independent_sha256': sha(parent / 'fad-independent.json')})
    write_jsonl(out / 'registry.jsonl', registry)
    write_json(out / 'budget-ledger.json', {'opening_charged_t4_hours': 1, 'charged_t4_hours': 3,
               'attempts': {'r2-s1': {'charged_t4_hours': 1}, 'r2-s2': {'charged_t4_hours': 1}},
               'phase_cap_t4_hours': 60, 'gpu_submission_limit_t4_hours': 58, 'verification_reserve_t4_hours': 2})
    result = m.audit(out)
    assert result['status'] == 'clean' and result['registry_rows'] == 1422 and result['cpu_sources'] == 24
    assert read_jsonl(out / 'registry.jsonl') == registry
    Path(registry[0]['metric_receipt']).write_text('changed artifact')
    with pytest.raises(AssertionError, match='Hash mismatch'):
        m.audit(out)
