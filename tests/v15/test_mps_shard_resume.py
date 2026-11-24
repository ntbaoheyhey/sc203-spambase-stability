"""Protect immutable shard evidence from replay after an interrupted write."""
import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path('scripts/v15').resolve()))
from mps_shard import verify_resume
from common import put,artifact


def test_complete_hash_verified_skip_and_tamper_rejection(tmp_path):
    folder=tmp_path/'source';folder.mkdir()
    wave=tmp_path/'wave.npy';wave.write_bytes(b'complete waveform fixture')
    put(folder/'receipt.json',{'identity_sha256':'locked','outputs':{'audio':artifact(wave)}})
    assert verify_resume(folder,'locked')['identity_sha256']=='locked'
    with pytest.raises(AssertionError):verify_resume(folder,'different')
    wave.write_bytes(b'changed')
    with pytest.raises(AssertionError,match='hash mismatch'):verify_resume(folder,'locked')


def test_consumed_intent_never_replayed(tmp_path):
    folder=tmp_path/'source';folder.mkdir()
    put(folder/'intent.json',{'sent':True})
    with pytest.raises(AssertionError,match='without replay'):verify_resume(folder,'locked')
    assert verify_resume(tmp_path/'absent','locked') is None
