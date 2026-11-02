import json
import sys
from pathlib import Path

import pytest
import requests
from msr_lab import assets, download


class Response:
    def __init__(self, body=b'fixture', payload=None):
        self.body, self.payload = body, payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def raise_for_status(self):
        pass

    def iter_content(self, size):
        return [self.body]

    def json(self):
        return self.payload


def test_download_atomic_retry_cache_and_final_failure(tmp_path, monkeypatch):
    calls = []
    def get(*args, **kwargs):
        calls.append(args)
        if len(calls) == 1:
            raise requests.ConnectionError('fixture failure')
        return Response()
    monkeypatch.setattr(download.requests, 'get', get)
    monkeypatch.setattr(download.time, 'sleep', lambda delay: None)
    dst = tmp_path / 'file'
    assert download.fetch('fixture', dst).read_bytes() == b'fixture'
    assert not dst.with_name('file.partial').exists()
    download.fetch('fixture', dst)
    assert len(calls) == 2
    def fail(*args, **kwargs):
        raise requests.ConnectionError('always fails')
    monkeypatch.setattr(download.requests, 'get', fail)
    with pytest.raises(requests.ConnectionError):
        download.fetch('fixture', tmp_path / 'failed')


def test_pins_url_and_challenge_stratified_selection(tmp_path, monkeypatch):
    monkeypatch.setattr(download, 'ROOT', tmp_path)
    (tmp_path / 'configs').mkdir()
    (tmp_path / 'configs/data_pins.json').write_text(json.dumps({'challenge_dataset_revision': 'pinned'}))
    assert download.revision('MSRChallenge/2025TestSet', 'dataset') == 'pinned'
    monkeypatch.setattr(download.requests, 'get', lambda *args, **kw: Response(payload={'sha': 'resolved'}))
    assert download.revision('fixture') == 'resolved'
    assert '%20' in download.hf_url('fixture', 'rev', 'some file', True)
    rows = [{'file_id': str(i), 'instrument': 'Vocals', 'has_target': True,
             'subset': subset, 'mixture_file_name': f'mix/{i}.flac', 'target_file_name': f'target/{i}.flac'}
            for i, subset in enumerate(['non-blind', 'non-blind', 'streaming', 'streaming'])]
    def fetch(url, path):
        path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(('\n'.join(json.dumps(r) for r in rows)).encode() if path.name == 'metadata.jsonl' else path.name.encode())
        return path
    monkeypatch.setattr(download, 'fetch', fetch)
    out = tmp_path / 'manifest.jsonl'
    download.prepare_challenge(['vocals'], 1, 203, out)
    chosen = [json.loads(line) for line in out.read_text().splitlines()]
    assert len(chosen) == 2 and len({r['condition'] for r in chosen}) == 2
    assert all(not Path(r['mixture']).is_absolute() for r in chosen)
    assert all('not_verified_song' in r['group_basis'] for r in chosen)
    with pytest.raises(ValueError, match='No paired'):
        download.prepare_challenge(['bass'], 1, 203, out)


def test_remote_zip_selection_and_checkpoint_manifest(tmp_path, monkeypatch):
    import remotezip
    class Archive:
        def __init__(self, *args, **kwargs):
            pass
        def __enter__(self):
            return self
        def __exit__(self, *args):
            return False
        def namelist(self):
            return ['Vocals/target/1.flac', 'Vocals/mixture/1_DT0.flac']
        def read(self, name):
            return name.encode()
    monkeypatch.setattr(remotezip, 'RemoteZip', Archive)
    monkeypatch.setattr(download, 'ROOT', tmp_path)
    monkeypatch.setattr(download, 'revision', lambda *args: 'pinned')
    out = tmp_path / 'manifest.jsonl'
    download.prepare_bench('vocals', 1, [0], 203, out)
    assert json.loads(out.read_text())['clip_id'] == '1_DT0'
    with pytest.raises(ValueError, match='Cannot locate'):
        download.prepare_bench('vocals', 1, [4], 203, out)
    with pytest.raises(ValueError, match='no matched'):
        download.prepare_bench('vocals', 0, [0], 203, out)
    monkeypatch.setattr(assets, 'ROOT', tmp_path)
    (tmp_path / 'configs').mkdir()
    (tmp_path / 'configs/artifact_pins.json').write_text(json.dumps({'xlance_checkpoint_revision': 'x', 'uformer_checkpoint_revision': 'u'}))
    def fetch(url, path):
        path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(b'fixture weights')
        return path
    monkeypatch.setattr(assets, 'fetch', fetch)
    monkeypatch.setattr(sys, 'argv', ['assets', '--stems', 'vocals', '--restoration', '--uformer'])
    assets.main()
    manifest = json.loads((tmp_path / 'checkpoints/manifest.json').read_text())
    assert {r['local'] for r in manifest} == {'vox_mss.pth', 'denoise.pth', 'dereverb.pth', 'uformer_vocals.pth'}
    assert all(len(r['sha256']) == 64 for r in manifest)
