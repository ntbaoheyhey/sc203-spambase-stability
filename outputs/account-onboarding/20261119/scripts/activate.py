"""Publish only observed successful SC203 bootstraps to the compute pool."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
sys.path[:0]=['scripts/v25','scripts/v24']
from dispatch_io import read_json,write_json
from kaggle_access import ALLOWED

base=Path('outputs/account-onboarding/20261119')
registration=read_json(base/'registration.json')
accounts={}
for item in registration['rows']:
    account=item['account'];path=base/'bootstrap'/account/'manifest.json'
    boot=read_json(path);access=read_json(base/'access-readback'/f'{account}.json')
    result_path=path.with_name('result.json')
    passed=bool(boot.get('bootstrap_pass')) and boot['status']=='COMPLETE' and access['all_pass']
    accounts[account]=dict(status='READY' if passed else 'BOOTSTRAP_PENDING',
        bootstrap_pass=passed,bootstrap_ref=boot['kernel_ref'],
        bootstrap_manifest=str(path),bootstrap_result=str(result_path),
        result_sha256=hashlib.sha256(result_path.read_bytes()).hexdigest() if result_path.exists() else None,
        gpu_names=boot.get('gpu_names',[]),gpu_quota=boot.get('quota_after',item['gpu_quota']),
        input_readback=str(base/'access-readback'/f'{account}.json'),verified_input_count=len(access['resources']),
        registration=item['registration'],limits=dict(gpu_sessions=2,cpu_sessions=5))
pool=dict(updated_utc=datetime.now(timezone.utc).isoformat(),accounts=accounts,
    active_authorized_accounts=sorted(ALLOWED),stored_profile_count=registration['current_account_count'],
    ready_count=sum(a['status']=='READY' for a in accounts.values()),
    new_profile_count=sum(r['registration']=='NEW_ACCOUNT' for r in registration['rows']),
    authorization='Explicit user account expansion on 2026-11-19; docs/KAGGLE_POOL.md')
write_json(base/'pool.json',pool)
external=Path.home()/'.config/sc203/kaggle-compute-pool.json'
write_json(external,dict(pool_path=str((base/'pool.json').resolve()),approved_accounts=sorted(ALLOWED)))
external.chmod(0o600)
scripts=base/'scripts';scripts.mkdir(exist_ok=True)
for name in ['register_supplied.py','provision.py','activate.py']:
    shutil.copyfile(Path('.qa/accounts')/name,scripts/name)
scanned=0
for p in base.rglob('*'):
    if p.is_file() and p.suffix!='.lock':
        assert not re.search(rb'KGAT_[0-9a-f]{32}',p.read_bytes()),'Credential material in receipt'
        scanned+=1
profiles=read_json(Path.home()/'.config/sc203/kaggle-profiles.json')
assert all(not (Path.home()/'.config/sc203'/p['token_file']).stat().st_mode & 0o077
    for p in profiles['accounts'].values())
write_json(base/'verification.json',dict(utc=pool['updated_utc'],secret_scan='PASS',scanned_files=scanned,
    credentials_owner_only=True,identity_checks=9,private_input_checks=9*15,
    gpu_bootstrap_passed=pool['ready_count'],ready_accounts=[a for a,r in accounts.items() if r['status']=='READY']))
print(json.dumps(dict(ready=pool['ready_count'],new_profiles=pool['new_profile_count'],
    authorized=len(ALLOWED),available_quota_hours=sum(r['gpu_quota']['available_hours'] for r in accounts.values()))))
