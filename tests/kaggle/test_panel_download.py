import hashlib
import json
from contextlib import nullcontext
from pathlib import Path
import runpy
import sys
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


def test_failed_artifact_keeps_progress_for_other_workers(tmp_path, monkeypatch):
    script = runpy.run_path(str(Path(__file__).parents[2] / "scripts/v5/fetch_output.py"))
    main = script["main"]
    files = [SimpleNamespace(file_name=f"evidence/{name}") for name in ("first", "failed", "last")]
    response = SimpleNamespace(files=files, next_page_token="")
    client = SimpleNamespace(kernels=SimpleNamespace(kernels_api_client=SimpleNamespace(
        list_kernel_session_output=lambda _: response)))
    api = SimpleNamespace(kernels_status=lambda _: SimpleNamespace(status=SimpleNamespace(name="COMPLETE")),
                          build_kaggle_client=lambda: nullcontext(client))
    monkeypatch.setitem(main.__globals__, "authenticate", lambda _: api)
    monkeypatch.setitem(sys.modules, "kaggle.api.kaggle_api_extended",
                        SimpleNamespace(ApiListKernelSessionOutputRequest=SimpleNamespace))

    def fetch_fixture(item, out, *_):
        if item.file_name.endswith("failed"):
            raise RuntimeError("Private signed URL must not enter the progress receipt")
        path = out / item.file_name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"verified")
        return {"path": item.file_name, "bytes": 8, "sha256": hashlib.sha256(b"verified").hexdigest()}

    monkeypatch.setitem(main.__globals__, "fetch", fetch_fixture)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["fetch_output.py", "--kernel", "owner/sc203-v5-fixture",
        "--out", "outputs/fixture", "--prefix", "evidence/", "--workers", "1"])
    with pytest.raises(RuntimeError, match="incomplete for 1 artifacts"):
        main()
    out = tmp_path / "outputs/fixture"
    progress = json.loads((out / "transfer-progress.json").read_text())
    assert (progress["completed"], progress["failed"], progress["expected"]) == (2, 1, 3)
    assert (out / "evidence/last").read_bytes() == b"verified"
    assert not (out / "transfer.json").exists()
    failures = json.loads((out / "transfer-failures.json").read_text())
    assert failures["files"] == [{"path": "evidence/failed", "error_type": "RuntimeError"}]
