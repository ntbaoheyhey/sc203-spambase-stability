import importlib.util
from pathlib import Path
from unittest.mock import Mock

import pytest

from sonic_refine.common import sha, write_json


@pytest.fixture
def launcher(tmp_path, monkeypatch):
    scripts = Path(__file__).resolve().parents[2] / 'scripts/v8'
    monkeypatch.syspath_prepend(str(scripts))
    spec = importlib.util.spec_from_file_location('resume_launcher_test', scripts / 'resume_after_upload.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.chdir(tmp_path)
    module.OUT = Path('outputs/test')
    folder = module.OUT / 'dataset-s1'
    folder.mkdir(parents=True)
    Path('sealed.py').write_text('frozen source')
    for name in ('r1-lock.json', 'audio-adapter-lock.json', 'r2-analysis-code-lock.json'):
        write_json(module.OUT / name, {'files': {'sealed.py': sha('sealed.py')}})
    write_json(module.OUT / 'budget-ledger.json', {'phase_cap_t4_hours': 60,
               'gpu_submission_limit_t4_hours': 58, 'verification_reserve_t4_hours': 2,
               'charged_t4_hours': 23.693539570463336})
    module.authenticate = Mock()
    module.verify_dataset = Mock()
    module.upload_writer_active = Mock(return_value=False)
    monkeypatch.setattr(module.subprocess, 'Popen', Mock())
    return module, folder


def test_stop_prevents_preparation_or_driver(launcher):
    module, _ = launcher
    Path('STOP').touch()
    with pytest.raises(InterruptedError):
        module.main()
    module.authenticate.assert_not_called()
    module.subprocess.Popen.assert_not_called()


def test_source_drift_prevents_driver(launcher):
    module, _ = launcher
    Path('sealed.py').write_text('changed source')
    with pytest.raises(AssertionError, match='Sealed source changed'):
        module.main()
    module.subprocess.Popen.assert_not_called()


def test_missing_response_stops_without_upload_or_driver(launcher):
    module, _ = launcher
    with pytest.raises(AssertionError, match='Upload response missing'):
        module.main()
    module.authenticate.assert_not_called()
    module.verify_dataset.assert_not_called()
    module.subprocess.Popen.assert_not_called()


def test_verified_dataset_closes_missing_preparation_only(launcher):
    module, folder = launcher
    write_json(folder / 'upload.json', {'status': 'success'})
    write_json(folder / 'build.json', {'sha256': 'sealed-archive-hash'})
    write_json(folder / 'verified.json', {'status': 'verified_private',
               'dataset': 'aajayagh/sc203-v8-inputs-20261107-s1',
               'build_sha256': sha(folder / 'build.json')})
    prior = (folder / 'verified.json').read_bytes()
    module.finish_input_preparation()
    receipt = module.OUT / 'input-preparation-s1.json'
    first = receipt.read_bytes()
    module.finish_input_preparation()
    assert receipt.read_bytes() == first
    assert (folder / 'verified.json').read_bytes() == prior
    module.authenticate.assert_not_called()
    module.verify_dataset.assert_not_called()


def test_stop_during_upload_wait_prevents_next_stage(launcher, monkeypatch):
    module, _ = launcher
    module.upload_writer_active.return_value = True
    monkeypatch.setattr(module.time, 'sleep', lambda _: Path('STOP').touch())
    with pytest.raises(InterruptedError):
        module.main()
    module.authenticate.assert_not_called()
    module.subprocess.Popen.assert_not_called()
