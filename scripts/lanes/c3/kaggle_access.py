"""Small SC203-only Kaggle access helpers; credentials never enter artifacts."""
import contextlib
from functools import partial
import io
import json
import os
import tempfile
from pathlib import Path

ALLOWED = {"aajayagh", "lquangnhtt", "sirvesta128", "mnhcutephoomaique",
           "vientaifjs", "tietietie", "cementtttt", "tnpham1710",
           # Explicit user expansion, identity/API verified 2026-11-19.
           "doanemily", "hngnguynqucc", "vyonle", "khanhvyk", "vanthinhh",
           "nthkhanh", "maitvng", "gianghuongtruong", "hoangan269"}


def authenticate(account):
    if account not in ALLOWED or Path("STOP").exists():
        raise RuntimeError("Account outside SC203 or active STOP")
    directory = Path.home() / ".config/sc203"
    profiles = json.loads((directory / "kaggle-profiles.json").read_text())
    name = profiles["accounts"][account]["token_file"]
    assert Path(name).name == name
    credential = directory / name
    assert credential.stat().st_mode & 0o077 == 0
    os.environ["KAGGLE_CONFIG_DIR"] = str(Path(tempfile.gettempdir()) / "sc203-c3-empty-kaggle-config")
    os.environ["KAGGLE_ENABLE_OAUTH"] = "false"
    for key in ("KAGGLE_USERNAME", "KAGGLE_KEY"):
        os.environ.pop(key, None)
    os.environ["KAGGLE_API_TOKEN"] = credential.read_text().strip()
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        from kaggle import api
        if api.config_values.get(api.CONFIG_NAME_USER) != account:
            if not api._authenticate_with_access_token():
                raise RuntimeError("SC203 identity could not be verified")
    assert api.config_values.get(api.CONFIG_NAME_USER) == account
    os.environ.pop("KAGGLE_API_TOKEN", None)
    return api


@contextlib.contextmanager
def metadata_client(api):
    """Bound network reads on this authenticated SDK connection only."""
    with api.build_kaggle_client() as client:
        # The pinned SDK creates its requests session on entry and omits a timeout in send().
        session = client.http_client()._session
        original = session.send
        session.send = partial(original, timeout=(10, 35))
        try:
            yield client
        finally:
            session.send = original


def quota(api):
    from kagglesdk.kernels.types.kernels_api_service import ApiGetAcceleratorQuotaStatisticsRequest
    with metadata_client(api) as client:
        q = client.kernels.kernels_api_client.get_accelerator_quota_statistics(
            ApiGetAcceleratorQuotaStatisticsRequest()).gpu_quota
    return {"used_hours": q.time_used.total_seconds() / 3600,
            "reserved_hours": q.time_reserved.total_seconds() / 3600,
            "available_hours": (q.total_time_allowed - q.time_used - q.time_reserved).total_seconds() / 3600}


def output_pages(api, ref):
    from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest
    request = ApiListKernelSessionOutputRequest()
    request.user_name, request.kernel_slug = ref.split("/")
    assert request.user_name in ALLOWED
    while True:
        with api.build_kaggle_client() as client:
            page = client.kernels.kernels_api_client.list_kernel_session_output(request)
        yield page
        if not page.next_page_token:
            break
        request.page_token = page.next_page_token
