import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
sys.path.insert(0,str(Path('scripts/v15').resolve()))
from dataset_request import private_dataset_request,create_once
from kagglesdk.datasets.types.dataset_api_service import ApiDatasetNewFile

def test_private_request_uses_new_sdk_type():
    r=private_dataset_request('lquangnhtt','test-s2','Test','MOCK')
    assert r.is_private is True and isinstance(r.files[0],ApiDatasetNewFile)
    assert r.owner_slug=='lquangnhtt' and r.license_name=='other'

@pytest.mark.parametrize('response',[None,SimpleNamespace(error='bad')])
def test_ambiguous_create_is_not_retried(response):
    r=private_dataset_request('lquangnhtt','test-s2','Test','MOCK')
    c=Mock();c.create_dataset.return_value=response
    with pytest.raises(RuntimeError):create_once(c,r)
    c.create_dataset.assert_called_once_with(r)

def test_success_preserves_response_and_one_call():
    r=private_dataset_request('aajayagh','test','Test','MOCK');c=Mock()
    c.create_dataset.return_value=SimpleNamespace(error='',status='pending')
    assert create_once(c,r).status=='pending'
    c.create_dataset.assert_called_once_with(r)

def test_public_and_unapproved_are_rejected_before_network():
    with pytest.raises(ValueError):private_dataset_request('FORBIDDEN','test','Test','MOCK')
    r=private_dataset_request('aajayagh','test','Test','MOCK');r.is_private=False;c=Mock()
    with pytest.raises(ValueError):create_once(c,r)
    c.create_dataset.assert_not_called()
