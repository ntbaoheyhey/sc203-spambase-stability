"""Read and preserve fresh explicit-account quota for the matched F0 binding."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16', 'src']
from phase_r_step import checkpoint, progress, reenter, sha, utc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('account', choices=['lquangnhtt'])
    parser.add_argument('--remote', type=Path)
    args = parser.parse_args()
    if args.remote:
        from remote_v20c import Session
        from quota_sdk import fetch_quota
        from common import redact
        session = None
        result = dict(utc=utc(), account=args.account, new_jobs=0, gpu_hours=0)
        try:
            session = Session(args.account, args.remote / 'transport',
                              {'GetAcceleratorQuotaStatistics'}, read_only_account_lock=True)
            session.operation = 'v22_matched_f0_fresh_quota_only'
            quota = fetch_quota(session.api).gpu_quota
            identity = json.loads((args.remote / 'transport/identity.json').read_text())
            result.update(status='VERIFIED_FRESH_SC203_GPU_QUOTA',
                verified_identity=identity['verified_username'],
                total_t4_hours=quota.total_time_allowed.total_seconds() / 3600,
                used_t4_hours=quota.time_used.total_seconds() / 3600,
                reserved_t4_hours=quota.time_reserved.total_seconds() / 3600,
                available_t4_hours=(quota.total_time_allowed-quota.time_used-quota.time_reserved).total_seconds() / 3600)
            assert result['verified_identity'] == args.account
        except BaseException as exc:
            result.update(status='PARKED_QUOTA_OBSERVATION', error_type=type(exc).__name__,
                          message=redact(str(exc)))
        finally:
            if session is not None:
                session.close()
        with (args.remote / 'receipt.json').open('x') as stream:
            json.dump(result, stream, indent=2)
            stream.write('\n')
        return
    documents = reenter()
    progress('PRE-STEP v22/matched F0 fresh quota: authority=AUTHORIZATION.md v22 V.4 and sections 5b/5e; duplicate check=read-only explicit-account resource observation, no job or metric intent; account=' + args.account + '; GPU=0. Preserve both unsubmitted arms; verify identity through the SC203 adapter and record actual remaining quota without reserving it.')
    dest = Path('outputs/v16_20261108T162135Z/v22/f0-quota') / utc().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(__file__, dest / Path(__file__).name)
    environment = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
    run = subprocess.run(['.qa/v15-remote/bin/python', __file__, args.account,
                          '--remote', str(dest)], env=environment,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    (dest / 'command.redacted.log').write_text(run.stdout.replace(str(Path.home()), '<HOME>'))
    result = json.loads((dest / 'receipt.json').read_text())
    (dest / 'operation.json').write_text(json.dumps(dict(utc=utc(), documents=documents,
        returncode=run.returncode, receipt=dict(path=str(dest / 'receipt.json'), sha256=sha(dest / 'receipt.json'))), indent=2) + '\n')
    progress('RESULT v22/matched F0 fresh quota: ' + result['status'] + '; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 record explicit-account matched F0 quota',
        'Use complete-cache audit and fresh quota to bind the two immutable F0 arms; each launch rechecks live quota and complete-session feasibility.', [dest])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), status=result['status'],
                         available_t4_hours=result.get('available_t4_hours'))), flush=True)
    if result['status'] != 'VERIFIED_FRESH_SC203_GPU_QUOTA':
        raise SystemExit(2)


if __name__ == '__main__':
    main()
