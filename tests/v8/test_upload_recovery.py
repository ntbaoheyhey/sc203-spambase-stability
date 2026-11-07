import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from sonic_refine.common import sha, write_json


@pytest.fixture
def recovery(tmp_path, monkeypatch):
    scripts = Path(__file__).resolve().parents[2] / 'scripts/v8'
    monkeypatch.syspath_prepend(str(scripts))
    spec = importlib.util.spec_from_file_location('upload_recovery_test', scripts / 'recover_input_upload.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.chdir(tmp_path)
    module.OUT = Path('outputs/test')
    folder = module.OUT / 'dataset-s1'
    (folder / 'payload').mkdir(parents=True)
    archive = folder / 'payload/SC203_v8_inputs.bin'
    archive.write_bytes(b'sealed input archive')
    ref = 'aajayagh/sc203-v8-inputs-20261107-s1'
    write_json(folder / 'build.json', {'sha256': sha(archive)})
    write_json(folder / 'upload-intent.json', {'dataset': ref, 'public': False,
                                              'build_sha256': sha(folder / 'build.json')})
    write_json(folder / 'payload/dataset-metadata.json', {'id': ref})
    absent = RuntimeError('not found or forbidden')
    absent.response = SimpleNamespace(status_code=403)
    api = Mock()
    api.dataset_status.side_effect = [absent, 'ready']
    api.dataset_list.side_effect = [[SimpleNamespace(ref='aajayagh/control')], []]
    api.dataset_create_new.return_value = SimpleNamespace(error=None, status='success')
    module.authenticate = Mock(return_value=api)
    module.verify_dataset = Mock()
    return module, api, folder, ref


def test_confirmed_absence_recovers_exact_ref_once(recovery):
    module, api, folder, ref = recovery
    prior = (folder / 'upload-intent.json').read_bytes()
    module.main(1)
    api.dataset_create_new.assert_called_once_with(str(folder / 'payload'), public=False,
                                                   quiet=True, convert_to_csv=False)
    assert (folder / 'upload-intent.json').read_bytes() == prior
    assert (folder / 'upload.json').exists()
    assert (module.OUT / 'input-preparation-s1.json').exists()


def test_existing_remote_dataset_only_reconciles(recovery):
    module, api, folder, _ = recovery
    api.dataset_status.side_effect = ['ready']
    module.main(1)
    api.dataset_create_new.assert_not_called()
    module.verify_dataset.assert_called_once_with(1)
    assert not (folder / 'upload-recovery-1-intent.json').exists()


def test_later_inventory_page_prevents_duplicate(recovery):
    module, api, _, ref = recovery
    api.dataset_list.side_effect = [[SimpleNamespace(ref='aajayagh/control')],
                                     [SimpleNamespace(ref=ref)], []]
    with pytest.raises(AssertionError, match='exists in owner inventory'):
        module.main(1)
    api.dataset_create_new.assert_not_called()


def test_private_control_failure_is_not_absence(recovery):
    module, api, _, _ = recovery
    absent = api.dataset_status.side_effect
    api.dataset_status.side_effect = [next(absent), 'error']
    with pytest.raises(AssertionError):
        module.main(1)
    api.dataset_create_new.assert_not_called()


def test_recovery_intent_prevents_second_upload(recovery):
    module, api, folder, _ = recovery
    write_json(folder / 'upload-recovery-1-intent.json', {'interrupted': True})
    with pytest.raises(AssertionError, match='Recovery already attempted'):
        module.main(1)
    api.dataset_create_new.assert_not_called()
