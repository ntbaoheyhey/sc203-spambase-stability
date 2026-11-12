"""One private-input permission/readback operation for a committed job plan."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('action', choices=['grant', 'verify'])
p.add_argument('plan', type=Path)
p.add_argument('--index', type=int)
p.add_argument('--account')
args = p.parse_args()
docs = reenter()
root = Path('outputs/v16_20261108T162135Z/v21')
plan = args.plan
assert subprocess.check_output(['git', 'show', 'HEAD:'+str(plan)]) == plan.read_bytes()
jobs = read(plan)['jobs']
refs = sorted({ref for job in jobs for ref in job['source_refs']})
if args.action == 'grant':
    assert args.index is not None and 0 <= args.index < len(refs)
    source = refs[args.index]
    account = source.split('/')[0]
    assert account not in {j['account'] for j in jobs if source in j['source_refs']}
    argv = ['scripts/v21/grant_private_inputs.py', str(plan), str(args.index)]
    receipts = root/'private-grants'
    expected = 'PRIVATE_VIEWERS_VERIFIED'
else:
    source = None
    account = args.account
    assert len([j for j in jobs if j['account'] == account]) == 1
    argv = ['scripts/v21/verify_shared_inputs.py', str(plan), account]
    receipts = root/'recipient-verification'
    expected = 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
prior = [path for path in receipts.glob('*/result.json')
         if read(path).get('plan', {}).get('sha256') == sha(plan)
         and read(path).get('status') == expected
         and (read(path).get('ref') == source if source else read(path).get('account') == account)]
if prior:
    print(json.dumps(dict(status='REUSE_EXISTING_VERIFIED_RECEIPT', receipt=str(prior[-1]))))
    raise SystemExit(0)
before = set(receipts.glob('*/result.json'))
progress('PRE-STEP 5e/private plan input '+args.action+': authority=AUTHORIZATION.md private-sharing interpretation and fix-3; duplicate check=committed plan '+str(plan)+' and original source identities/receipts; account='+account+', GPU=0. Preserve private visibility and existing IAM bindings; no metric, job or audio transfer.')
dest = root/'operations'/('plan-access-'+args.action+'-'+utc().replace(':', ''))
dest.mkdir(parents=True, exist_ok=False)
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home()/'.config/sc203'))
with (dest/'command.log').open('x') as stream:
    run = subprocess.run(['.qa/v15-remote/bin/python', '.qa/v21/scripts/run_sc203_all_locks_v23.py', *argv], env=env, stdout=stream, stderr=subprocess.STDOUT)
(dest/'command.redacted.log').write_text((dest/'command.log').read_text().replace(str(Path.home()), '<HOME>'))
created = sorted(set(receipts.glob('*/result.json'))-before)
matches = [path for path in created if read(path).get('plan', {}).get('sha256') == sha(plan)
           and (read(path).get('ref') == source if source else read(path).get('account') == account)]
assert len(matches) == 1, 'Reconcile original operation before further calls'
receipt = read(matches[0])
ok = run.returncode == 0 and receipt['status'] == expected
result = dict(utc=utc(), action=args.action, account=account, source=source, passed=ok,
              status=receipt['status'], reentry_documents=docs,
              plan=dict(path=str(plan),sha256=sha(plan)),
              receipt=dict(path=str(matches[0]),sha256=sha(matches[0])), new_jobs=0, metric_calls=0)
(dest/'result.json').write_text(json.dumps(result,indent=2)+'\n')
shutil.copyfile(__file__,dest/'plan_input_access.py')
paths = [dest/'result.json',dest/'command.redacted.log',dest/'plan_input_access.py',matches[0].parent]
if not ok:
    with Path('docs/v21/BLOCKED.md').open('a') as stream:
        stream.write('\n## '+utc()+' — private plan access parked\n\n- Item: '+receipt['status']+'.\n- Evidence: `'+str(dest/'result.json')+'`.\n- Attempts: one bounded operation; zero metrics/jobs.\n- Next alternative: inspect transport, retain verified owner-local route, continue independent work.\n- User decision: none for existing private six-account scope.\n')
    paths.append('docs/v21/BLOCKED.md')
progress('RESULT 5e/private plan input '+args.action+': '+result['status']+'; evidence='+str(dest/'result.json'))
checkpoint('v21 private plan input '+args.action+' '+account,
    'Finish original F0 score collections and exact private gate inputs. After 19 complete partitions per arm, run its unchanged Kaggle CPU seal audit and gate; continue original blend owners. F1/F2 remain gated.',paths)
print(json.dumps(dict(status=result['status'],receipt=str(dest/'result.json'))),flush=True)
if not ok:
    raise SystemExit(2)
