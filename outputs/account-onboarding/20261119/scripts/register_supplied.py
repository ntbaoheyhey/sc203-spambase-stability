"""Verify explicitly supplied SC203 credentials without printing secrets."""
import contextlib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import fcntl
import getpass
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

DIRECTORY = Path.home() / '.config/sc203'
REPORT = Path('outputs/account-onboarding/20261119/registration.json')

def utc():
    return datetime.now(timezone.utc).isoformat()

def atomic(path, data):
    fd, name = tempfile.mkstemp(prefix='.sc203-', dir=path.parent)
    with os.fdopen(fd, 'w') as out:
        json.dump(data, out, indent=2)
        out.write('\n')
    os.chmod(name, 0o600)
    os.replace(name, path)

def worker():
    token = sys.stdin.read().strip()
    os.environ['KAGGLE_API_TOKEN'] = token
    os.environ['KAGGLE_ENABLE_OAUTH'] = 'false'
    os.environ['KAGGLE_CONFIG_DIR'] = tempfile.mkdtemp(prefix='sc203-onboarding-')
    for key in ('KAGGLE_USERNAME', 'KAGGLE_KEY'):
        os.environ.pop(key, None)
    row = {'checked_utc': utc()}
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            from kaggle import api
            account = api.config_values.get(api.CONFIG_NAME_USER)
            assert account and re.fullmatch(r'[a-zA-Z0-9_-]+', account)
            row.update(account=account, authentication='PASS')
            from kagglesdk.kernels.types.kernels_api_service import ApiGetAcceleratorQuotaStatisticsRequest
            with api.build_kaggle_client() as client:
                result = client.kernels.kernels_api_client.get_accelerator_quota_statistics(ApiGetAcceleratorQuotaStatisticsRequest())
            q = result.gpu_quota
            row['gpu_quota'] = dict(used_hours=q.time_used.total_seconds()/3600,
                reserved_hours=q.time_reserved.total_seconds()/3600,
                available_hours=(q.total_time_allowed-q.time_used-q.time_reserved).total_seconds()/3600,
                total_hours=q.total_time_allowed.total_seconds()/3600)
            row['api_check'] = 'PASS'
    except BaseException as error:
        row.update(error_type=type(error).__name__, api_check='FAIL')
        response = getattr(error, 'response', None)
        if response is not None:
            row['http_status'] = response.status_code
        row.setdefault('authentication', 'FAIL')
    print(json.dumps(row), flush=True)

def main():
    if '--worker' in sys.argv:
        worker()
        return
    raw = getpass.getpass('Paste supplied tokens on one line (hidden): ')
    tokens = re.findall(r'KGAT_[0-9a-f]{32}', raw)
    assert len(tokens) == 9, 'Expected nine supplied credentials'
    del raw
    before = json.loads((DIRECTORY/'kaggle-profiles.json').read_text())
    known = {}
    for account, value in before['accounts'].items():
        known[(DIRECTORY/value['token_file']).read_text().strip()] = account
    rows = []
    for i, token in enumerate(tokens, 1):
        row = dict(input_index=i, duplicate_token_in_batch=tokens.index(token)+1 != i,
            existing_token_account=known.get(token))
        rows.append(row)
        print(json.dumps(dict(event='DUPLICATE_CHECK', **row)), flush=True)
    def verify(item):
        i, token = item
        try:
            p = subprocess.run([sys.executable, __file__, '--worker'], input=token,
                text=True, capture_output=True, timeout=100)
            result = json.loads(p.stdout)
        except BaseException as error:
            result = dict(authentication='FAIL', error_type=type(error).__name__)
        return i, result
    with ThreadPoolExecutor(max_workers=3) as executor:
        for i, result in executor.map(verify, enumerate(tokens)):
            rows[i].update(result)
            print(json.dumps(dict(event='VERIFIED', **rows[i])), flush=True)
    with (DIRECTORY/'.kaggle-profiles.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with (DIRECTORY/'profiles-registration.lock').open('a') as old_lock:
            fcntl.flock(old_lock, fcntl.LOCK_EX)
            profiles = json.loads((DIRECTORY/'kaggle-profiles.json').read_text())
            stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
            atomic(DIRECTORY/f'kaggle-profiles-before-{stamp}.json', profiles)
            for row, token in zip(rows, tokens):
                if row.get('authentication') != 'PASS':
                    row['registration'] = 'NOT_REGISTERED'
                    continue
                account = row['account']
                row['existing_account'] = account in profiles['accounts']
                if account in profiles['accounts']:
                    old = DIRECTORY/profiles['accounts'][account]['token_file']
                    if old.read_text().strip() == token:
                        row['registration'] = 'ALREADY_REGISTERED'
                        continue
                filename = f'kaggle-token-{account}-{stamp}'
                fd = os.open(DIRECTORY/filename, os.O_CREAT|os.O_EXCL|os.O_WRONLY, 0o600)
                with os.fdopen(fd, 'w') as out:
                    out.write(token+'\n')
                profiles['accounts'][account] = {'token_file': filename}
                row['registration'] = 'UPDATED_CREDENTIAL' if row['existing_account'] else 'NEW_ACCOUNT'
            atomic(DIRECTORY/'kaggle-profiles.json', profiles)
    report = dict(created_utc=utc(), input_count=len(tokens), unique_token_count=len(set(tokens)),
        previous_account_count=len(before['accounts']), current_account_count=len(profiles['accounts']),
        rows=rows, credentials_logged=False)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    atomic(REPORT, report)
    print(json.dumps(dict(event='REGISTRATION_SAVED', path=str(REPORT),
        previous_account_count=report['previous_account_count'],current_account_count=report['current_account_count'])),flush=True)

if __name__ == '__main__':
    main()
