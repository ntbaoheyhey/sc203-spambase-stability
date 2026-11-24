"""Read one recipient in one process; no IAM write or audio/tensor download."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import requests
from account_pool_c3 import metadata
from guard_c3 import guard
from kaggle_access import authenticate, output_pages


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('job'); parser.add_argument('recipient')
    args = parser.parse_args(); lease = guard()
    assert args.recipient in {account for accounts in lease['leases'].values() for account in accounts}
    assert args.job.startswith('c3-v33-') and '/' not in args.job
    folder = Path('outputs/lanes/c3/jobs') / args.job
    manifest = json.loads((folder / 'manifest.json').read_text())
    assert manifest['status'] == 'COMPLETE' and manifest['private_verified']
    path = folder / 'collected' / manifest['result_path']
    expected = hashlib.sha256(path.read_bytes()).hexdigest()
    api = authenticate(args.recipient)
    observed = metadata(api, 'kernel', manifest['kernel_ref'])
    assert observed['private'] and observed['version'] == manifest['version']
    assert observed['source_sha256'] == manifest['script_sha256']
    checked = 0; counts = dict(audio=0, tensors=0)
    for page in output_pages(api, manifest['kernel_ref']):
        for item in page.files:
            if item.file_name == manifest['result_path']:
                digest = hashlib.sha256(); size = 0
                with requests.get(item.url, timeout=40, stream=True) as response:
                    response.raise_for_status()
                    for block in response.iter_content(65536):
                        size += len(block); assert size < 5_000_000
                        digest.update(block)
                assert digest.hexdigest() == expected; checked += 1
            if item.file_name.endswith(('.flac', '.wav')): counts['audio'] += 1
            if item.file_name.endswith('.npz'): counts['tensors'] += 1
    assert checked == 1
    result = dict(status='PRIVATE_RECIPIENT_RESULT_VERIFIED', observed_utc=datetime.now(timezone.utc).isoformat(),
                  recipient=args.recipient, kernel_ref=manifest['kernel_ref'], metadata=observed,
                  result_sha256=expected, result_path=manifest['result_path'], artifact_filename_counts=counts,
                  audio_or_tensor_downloaded=False, numerical_consumer_verification=False,
                  iam_write=False, process_account_count=1)
    destination = Path('outputs/lanes/c3/provenance') / (args.job + '_readback_' + args.recipient + '.json')
    destination.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result))


if __name__ == '__main__': main()
