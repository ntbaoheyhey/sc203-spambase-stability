"""Download completed private Kaggle evidence with bounded parallel transfers."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
from pathlib import Path
import time

import requests

from sonic_refine.common import now, write_json


def fetch(item, out):
    path = out / item.file_name
    if not path.resolve().is_relative_to(out.resolve()):
        raise ValueError("Unsafe remote artifact path")
    path.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(4):
        try:
            with requests.get(item.url, stream=True, timeout=120) as response:
                response.raise_for_status()
                expected = response.headers.get("Content-Length")
                temporary = path.with_name(path.name + ".part")
                with temporary.open("wb") as stream:
                    for chunk in response.iter_content(1 << 20):
                        stream.write(chunk)
                if expected and not response.headers.get("Content-Encoding") and temporary.stat().st_size != int(expected):
                    raise ValueError("Incomplete output transfer")
                temporary.replace(path)
            return {"path": item.file_name, "bytes": path.stat().st_size}
        except (requests.RequestException, OSError, ValueError):
            if attempt == 3:
                raise RuntimeError(f"Output transfer failed for {item.file_name}") from None
            time.sleep(2 ** attempt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kernel", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--prefix", required=True)
    args = parser.parse_args()
    if args.out.is_absolute() or args.out.parts[0] != "outputs" or ".." in args.out.parts:
        raise ValueError("Use a relative v5 output directory")
    if not args.kernel.startswith("aajayagh/sc203-v5-"):
        raise ValueError("Expected an authorized private v5 kernel")
    os.environ["KAGGLE_API_TOKEN"] = (Path.home() / ".config/sc203/kaggle-token").read_text().strip()
    from kaggle import api
    from kaggle.api.kaggle_api_extended import ApiListKernelSessionOutputRequest

    status = api.kernels_status(args.kernel).to_dict()["status"]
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
    args.out.mkdir(parents=True, exist_ok=True)
    records = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        pending = [pool.submit(fetch, item, args.out) for item in files]
        for future in as_completed(pending):
            records.append(future.result())
            write_json(args.out / "transfer-progress.json", {"utc": now(), "completed": len(records),
                       "expected": len(files), "bytes": sum(record["bytes"] for record in records)})
            if len(records) % 25 == 0:
                print(f"Downloaded {len(records)}/{len(files)} artifacts", flush=True)
    write_json(args.out / "transfer.json", {"utc": now(), "kernel": args.kernel,
               "files": sorted(records, key=lambda record: record["path"]),
               "status": "downloaded_pending_hash_verification"})
    print(f"Downloaded all {len(files)} artifacts", flush=True)


if __name__ == "__main__":
    main()
