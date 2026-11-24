"""Dispatch only verified, unique prepared CPU cache owners; never retry intent."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import read, sha, utc, reenter

ROOT = Path('outputs/v16_20261108T162135Z')


def committed(path):
    path = Path(path)
    assert subprocess.check_output(['git','show','HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path),sha256=sha(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--accounts', nargs='+', required=True)
    parser.add_argument('--limit-per-account', type=int, default=3)
    args = parser.parse_args()
    allowed = {'aajayagh','lquangnhtt','mnhcutephoomaique','tietietie','vientaifjs'}
    assert set(args.accounts) <= allowed and 1 <= args.limit_per_account <= 4
    reenter()
    source = ROOT / 'v22/train-audio-reuse-preparation-v1/receipt.json'
    committed(source)
    jobs = read(source)['jobs']
    counts = {a:0 for a in args.accounts}
    failed = set()
    helper = '.qa/v21/scripts/phase_r_operation.py'
    subprocess.run(['python3','-m','py_compile',helper],check=True)
    for job in jobs:
        account = job['account']
        if account not in counts or account in failed or counts[account] >= args.limit_per_account:
            continue
        folder = Path(job['folder'])
        if (folder / 'submission-intent.json').exists() or (folder / 'submission.json').exists():
            print(json.dumps(dict(job=folder.name,status='PRESERVE_EXISTING_IDENTITY')),flush=True)
            continue
        assert not Path('STOP').exists() and shutil.disk_usage('.').free >= 50_000_000_000
        spec = read(folder / 'spec.json')
        assert not spec['gpu'] and spec['account'] == account
        committed(folder / 'spec.json')
        committed(folder / 'inputs.json')
        assert sha(spec['script']) == spec['script_sha256']
        assert not any(r['ref'] == spec['ref'] for r in read(ROOT / 'v20b/kaggle-runs.json')['runs'])
        union = ROOT / ('v22/train-cache-access-union-v1/' + account + '.json')
        committed(union)
        matches = [p for p in (ROOT / 'v21/recipient-verification').glob('*/result.json')
                   if read(p).get('account') == account and read(p).get('status') == 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
                   and read(p).get('plan',{}).get('sha256') == sha(union)]
        if not matches:
            print(json.dumps(dict(account=account,status='WAIT_FOR_ORIGINAL_UNION_VERIFICATION')),flush=True)
            failed.add(account)
            continue
        access = sorted(matches)[-1]
        committed(access)
        refs = {r['ref']:r for r in read(access)['inputs']}
        assert set(spec['kernels']) == set(job['source_refs']) <= set(refs)
        for ref in spec['kernels']:
            pin = refs[ref]['receipt']
            assert sha(pin['path']) == pin['sha256']
        dataset_checks = [p for p in (ROOT / 'v22/binary-evidence-transport-v1/private-access').glob('*/result.json')
                          if read(p).get('account') == account and read(p).get('status') == 'VERIFIED_PRIVATE_ACCESS']
        assert dataset_checks
        dataset_check = sorted(dataset_checks)[-1]
        committed(dataset_check)
        assert read(dataset_check)['dataset'] in spec['datasets']
        assert sha(job['runtime']['path']) == job['runtime']['sha256']
        runtime = read(job['runtime']['path'])
        assert runtime['status'] == 'PASS_OFFLINE_PINNED_BOOTSTRAP' and runtime['target_account'] == account
        binding = dict(utc=utc(),status='VERIFIED_UNIQUE_TRAIN_CACHE_ACCESS',union=committed(union),
                       original_verification=committed(access),subset=sorted(spec['kernels']),
                       binary_dataset=committed(dataset_check),runtime=job['runtime'],
                       expected_kaggle_download_bytes=job['expected_download_bytes'],mac_audio_download_bytes=0,
                       original_preparation=committed(source),new_permission_writes=0)
        with (folder / 'access-binding.json').open('x') as stream:
            json.dump(binding,stream,indent=2)
            stream.write('\n')
        shutil.copyfile(__file__,folder / 'dispatch_train_cache_v22.py')
        result = subprocess.run(['python3',helper,'submit',str(folder),'--next',
            'Continue verified unique train cache owners; collect original EC/audio errors before recovery; monitor first blend and prepare matched device profiling.'],
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        print(json.dumps(dict(account=account,job=folder.name,returncode=result.returncode,
                             status=read(folder / 'submission-result.json').get('status') if (folder / 'submission-result.json').exists() else 'NO_RECEIPT_RECONCILE')),
              flush=True)
        if result.returncode:
            print(result.stdout[-2000:].replace(str(Path.home()),'<HOME>'),flush=True)
            failed.add(account)
        else:
            counts[account] += 1
    print(json.dumps(dict(status='BOUNDED_DISPATCH_PASS_FINISHED',submitted=counts,parked_accounts=sorted(failed))),flush=True)


if __name__ == '__main__':
    main()
