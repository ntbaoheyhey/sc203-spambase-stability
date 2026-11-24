import importlib.util
from pathlib import Path
from unittest.mock import Mock

import pytest

from sonic_refine.common import write_json


@pytest.fixture
def driver(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location('analysis_driver_test', 'scripts/v8/continue_analysis.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.chdir(tmp_path)
    module.OUT = Path('outputs/test')
    module.OUT.mkdir(parents=True)
    module.check_locks = Mock()
    module.run_batch = Mock()
    return module


def test_stop_prevents_analysis(driver):
    Path('STOP').touch()
    with pytest.raises(InterruptedError):
        driver.main()
    driver.run_batch.assert_not_called()


def test_failed_gpu_driver_does_not_spin_or_analyze(driver):
    write_json(driver.OUT / 'driver-stop-example.json', {'error_type': 'RuntimeError'})
    with pytest.raises(RuntimeError, match='orchestration stopped'):
        driver.main()
    driver.run_batch.assert_not_called()


def test_unrecognized_shard_blocks_analysis(driver):
    write_json(driver.OUT / 'r2-s1/verification.json', {'status': 'mismatch'})
    with pytest.raises(AssertionError, match='not recognized'):
        driver.main()
    driver.run_batch.assert_not_called()


def test_log_redaction_removes_credentials_and_native_stack_paths(driver, monkeypatch):
    monkeypatch.setenv('KAGGLE_API_TOKEN', 'example-sensitive-value')
    result = driver.redact('File "/opt/runtime/library.py" token=example-sensitive-value https://example.org/object?signature=private')
    assert '/opt/runtime' not in result and 'example-sensitive-value' not in result and 'signature=private' not in result
    assert 'runtime-path/library.py' in result


def test_complete_analysis_resumes_without_repeating_bootstrap(driver):
    from sonic_refine.common import sha
    for index in (1, 2):
        write_json(driver.OUT / f'r2-s{index}/verification.json', {'status': 'verified'})
    summary = driver.OUT / 'r2-analysis/summary.json'
    write_json(summary, {'decisions': {'table1': {'recognized': True}}})
    report = Path('docs/v8/REPRODUCTION_REPORT.md')
    report.parent.mkdir(parents=True)
    report.write_text('Existing locked report')
    write_json(driver.OUT / 'r2-gate-F.json', {'summary_sha256': sha(summary),
               'report_sha256': sha(report), 'decision': 'diagnose_existing_data_only'})
    write_json(driver.OUT / 'registry-check.json', {'status': 'clean'})
    driver.main()
    driver.run_batch.assert_called_once_with([['audit_registry.py', '--write-receipt']], 'registry')
    assert (driver.OUT / 'r2-analysis-completion.json').exists()
