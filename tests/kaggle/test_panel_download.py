import hashlib
from pathlib import Path
import runpy
from types import SimpleNamespace

import pytest
import requests


@pytest.fixture
def downloader(monkeypatch):
    script = runpy.run_path(str(Path(__file__).parents[2] / "scripts/v5/fetch_output.py"))
    monkeypatch.setattr(script["time"], "sleep", lambda _: None)
    return script["fetch"]


class Response:
    def __init__(self, status, chunks, content_range=None):
        self.status_code = status
        self.chunks = chunks
        self.headers = {"Content-Range": content_range} if content_range else {}

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def raise_for_status(self):
        pass

    def iter_content(self, _):
        for chunk in self.chunks:
            if isinstance(chunk, Exception):
                raise chunk
            yield chunk


def item(data):
    return SimpleNamespace(file_name="bundle.bin", url="https://fixture.invalid/private", size=len(data))


def test_interrupted_download_resumes_and_checks_hash(tmp_path, monkeypatch, downloader):
    payload = b"abcdefgh"
    requests_seen = []
    responses = iter([Response(200, [payload[:3], requests.ConnectionError("interrupted")]),
                      Response(206, [payload[3:]], "bytes 3-7/8")])

    def get(url, **kwargs):
        requests_seen.append(kwargs["headers"])
        return next(responses)

    monkeypatch.setattr(requests, "get", get)
    expected = hashlib.sha256(payload).hexdigest()
    result = downloader(item(payload), tmp_path, expected)
    assert requests_seen == [{"Accept-Encoding": "identity"},
                             {"Accept-Encoding": "identity", "Range": "bytes=3-"}]
    assert (tmp_path / "bundle.bin").read_bytes() == payload
    assert result["sha256"] == expected and result["bytes"] == len(payload)
    assert not (tmp_path / "bundle.bin.part").exists()


def test_ignored_range_replaces_partial(tmp_path, monkeypatch, downloader):
    payload = b"complete"
    (tmp_path / "bundle.bin.part").write_bytes(b"old")
    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: Response(200, [payload]))
    downloader(item(payload), tmp_path, hashlib.sha256(payload).hexdigest())
    assert (tmp_path / "bundle.bin").read_bytes() == payload


def test_wrong_range_cannot_append_to_partial(tmp_path, monkeypatch, downloader):
    partial = tmp_path / "bundle.bin.part"
    partial.write_bytes(b"abc")
    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: Response(206, [b"wrong"], "bytes 2-6/8"))
    with pytest.raises(RuntimeError, match="Output transfer failed"):
        downloader(item(b"abcdefgh"), tmp_path)
    assert partial.read_bytes() == b"abc"
    assert not (tmp_path / "bundle.bin").exists()


def test_checksum_rejects_corrupt_completed_file_and_partial(tmp_path, monkeypatch, downloader):
    payload = b"verified"
    (tmp_path / "bundle.bin").write_bytes(b"corrupt!")
    (tmp_path / "bundle.bin.part").write_bytes(b"corrupt!")
    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: Response(200, [payload]))
    downloader(item(payload), tmp_path, hashlib.sha256(payload).hexdigest())
    assert (tmp_path / "bundle.bin").read_bytes() == payload


def test_verified_file_is_reused_without_network(tmp_path, monkeypatch, downloader):
    payload = b"verified"
    (tmp_path / "bundle.bin").write_bytes(payload)

    def unexpected(*args, **kwargs):
        raise AssertionError("Verified file should be reused")

    monkeypatch.setattr(requests, "get", unexpected)
    result = downloader(item(payload), tmp_path, hashlib.sha256(payload).hexdigest())
    assert result["bytes"] == len(payload)


def test_zero_byte_output_is_supported(tmp_path, monkeypatch, downloader):
    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: Response(200, []))
    result = downloader(item(b""), tmp_path)
    assert result["bytes"] == 0 and (tmp_path / "bundle.bin").read_bytes() == b""


def test_sdk_output_without_size_uses_http_length(tmp_path, monkeypatch, downloader):
    remote = SimpleNamespace(file_name="bundle.bin", url="https://fixture.invalid/private")
    response = Response(200, [b"payload"])
    response.headers["Content-Length"] = "7"
    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: response)
    assert downloader(remote, tmp_path)["bytes"] == 7


def test_sdk_partial_without_size_uses_content_range(tmp_path, monkeypatch, downloader):
    remote = SimpleNamespace(file_name="bundle.bin", url="https://fixture.invalid/private")
    (tmp_path / "bundle.bin.part").write_bytes(b"pay")
    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: Response(206, [b"load"], "bytes 3-6/7"))
    assert downloader(remote, tmp_path)["bytes"] == 7
    assert (tmp_path / "bundle.bin").read_bytes() == b"payload"
