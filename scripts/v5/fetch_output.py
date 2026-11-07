"""Download completed private Kaggle evidence with bounded parallel transfers."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import fcntl
from pathlib import Path
import re
import time

import requests

from sonic_refine.common import now, read_json, sha, write_json
from sonic_panel.kaggle_accounts import authenticate


def fetch(item, out, expected_sha256=None, expected_size=None):
    path = out / item.file_name
    if not path.resolve().is_relative_to(out.resolve()):
        raise ValueError("Unsafe remote artifact path")
    path.parent.mkdir(parents=True, exist_ok=True)
    expected_size = expected_size if expected_size is not None else getattr(item, "size", None)
    temporary = path.with_name(path.name + ".part")

    def complete(candidate):
        return (candidate.exists() and (expected_size is not None or expected_sha256 is not None)
                and (expected_size is None or candidate.stat().st_size == expected_size)
                and (expected_sha256 is None or sha(candidate) == expected_sha256))

    def record():
        return {"path": item.file_name, "bytes": path.stat().st_size, "sha256": sha(path)}

    if complete(path):
        return record()
    for attempt in range(8):
        try:
            if complete(temporary):
                temporary.replace(path)
                return record()
            offset = temporary.stat().st_size if temporary.exists() else 0
            if expected_size is not None and offset >= expected_size:
                temporary.unlink(missing_ok=True)
                offset = 0
            headers = {"Accept-Encoding": "identity"}
            if offset:
                headers["Range"] = f"bytes={offset}-"
            with requests.get(item.url, headers=headers, stream=True, timeout=(20, 30)) as response:
                if response.status_code == 416:
                    match = re.fullmatch(r"bytes \*/(\d+)", response.headers.get("Content-Range", ""))
                    if match and (expected_size is None or int(match[1]) == expected_size):
                        expected_size = int(match[1])
                        if complete(temporary):
                            temporary.replace(path)
                            return record()
                response.raise_for_status()
                if response.status_code == 206:
                    match = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", response.headers.get("Content-Range", ""))
                    if (not match or int(match[1]) != offset
                            or (expected_size is not None and int(match[3]) != expected_size)
                            or int(match[2]) < offset or int(match[2]) >= int(match[3])):
                        raise ValueError("Server returned an inconsistent byte range")
                    expected_size = int(match[3])
                    mode = "ab" if offset else "wb"
                elif response.status_code == 200:
                    # A server may ignore Range; replace the partial instead of duplicating bytes.
                    mode = "wb"
                    length = response.headers.get("Content-Length")
                    if length and not response.headers.get("Content-Encoding"):
                        if expected_size is not None and int(length) != expected_size:
                            raise ValueError("Remote output length differs from the locked size")
                        expected_size = int(length)
                else:
                    raise ValueError("Unexpected output response status")
                if expected_size is None:
                    raise ValueError("Remote output response lacks an exact size")
                if complete(path):
                    return record()
                with temporary.open(mode) as stream:
                    for chunk in response.iter_content(1 << 18):
                        stream.write(chunk)
                if temporary.stat().st_size != expected_size:
                    raise ValueError("Incomplete output transfer")
                if expected_sha256 is not None and sha(temporary) != expected_sha256:
                    temporary.unlink()
                    raise ValueError("Output checksum mismatch")
                temporary.replace(path)
            return record()
        except (requests.RequestException, OSError, ValueError):
            if attempt == 7:
                raise RuntimeError(f"Output transfer failed for {item.file_name}") from None
            time.sleep(min(2 ** attempt, 16))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kernel", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--prefix", required=True)
    parser.add_argument("--hash-manifest", type=Path, help="Optional locked file/hash manifest relative to prefix")
    parser.add_argument("--workers", type=int, default=12)
    args = parser.parse_args()
    if args.out.is_absolute() or args.out.parts[0] != "outputs" or ".." in args.out.parts:
        raise ValueError("Use a relative v5 output directory")
    if not 1 <= args.workers <= 12:
        raise ValueError("Use between one and twelve transfer workers")
    args.out.mkdir(parents=True, exist_ok=True)
    lock = (args.out / ".download.lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    if (args.out / "transfer.json").exists():
        raise ValueError("Preserve the completed transfer receipt")
    owner, slug = args.kernel.split("/")
    if not slug.startswith(("sc203-v5-", "sc203-v7b-")):
        raise ValueError("Expected an authorized private v5 or v7b kernel")
    api = authenticate(owner)
    from kaggle.api.kaggle_api_extended import ApiListKernelSessionOutputRequest

    status = api.kernels_status(args.kernel).status.name
    if status not in {"COMPLETE", "ERROR"}:
        raise ValueError("Wait for a terminal kernel status before downloading evidence")
    files, token = [], ""
    while True:
        with api.build_kaggle_client() as client:
            request = ApiListKernelSessionOutputRequest()
            request.user_name, request.kernel_slug = args.kernel.split("/")
            request.page_size = 100
            request.page_token = token
            response = client.kernels.kernels_api_client.list_kernel_session_output(request)
        files.extend(item for item in response.files if item.file_name.startswith(args.prefix))
        token = response.next_page_token
        if not token:
            break
    if not files or len(files) != len({item.file_name for item in files}):
        raise ValueError("Empty or duplicate artifact listing")
    identity = {"kernel": args.kernel, "prefix": args.prefix,
                "files": sorted(item.file_name for item in files)}
    identity_path = args.out / "transfer-identity.json"
    if identity_path.exists() and read_json(identity_path) != identity:
        raise ValueError("Remote output inventory changed; preserve the previous download")
    if not identity_path.exists():
        write_json(identity_path, identity)
    manifest = {}
    if args.hash_manifest:
        manifest = {args.prefix + name: item for name, item in read_json(args.hash_manifest)["files"].items()}
        if not set(manifest).issubset(identity["files"]):
            raise ValueError("Output listing lacks locked manifest files")
    records, failures = [], []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        pending = {pool.submit(fetch, item, args.out, manifest.get(item.file_name, {}).get("sha256"),
                               manifest.get(item.file_name, {}).get("bytes")): item.file_name for item in files}
        for future in as_completed(pending):
            try:
                records.append(future.result())
            except Exception as exc:
                failure = {"path": pending[future], "error_type": type(exc).__name__}
                failures.append(failure)
                print({"status": "artifact_failed", **failure}, flush=True)
            write_json(args.out / "transfer-progress.json", {"utc": now(), "completed": len(records),
                       "expected": len(files), "failed": len(failures),
                       "bytes": sum(record["bytes"] for record in records)})
            if (len(records) + len(failures)) % 25 == 0:
                print(f"Downloaded {len(records)}/{len(files)} artifacts", flush=True)
    if failures:
        write_json(args.out / "transfer-failures.json", {"utc": now(), "files": failures,
                   "status": "incomplete_preserved_for_resume"})
        raise RuntimeError(f"Output transfer incomplete for {len(failures)} artifacts")
    write_json(args.out / "transfer.json", {"utc": now(), "kernel": args.kernel,
               "files": sorted(records, key=lambda record: record["path"]),
               "status": "downloaded_pending_hash_verification"})
    print(f"Downloaded all {len(files)} artifacts", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        # SDK/request exceptions may embed signed URLs; keep transfer logs credential-free.
        print({"status": "failed", "error_type": type(exc).__name__}, flush=True)
        raise SystemExit(1)
