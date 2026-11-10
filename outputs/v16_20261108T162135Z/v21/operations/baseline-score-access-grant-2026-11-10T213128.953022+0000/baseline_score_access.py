"""Minimum private input grants/readback for the uniquely owned score pilot."""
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
p.add_argument('--index', type=int)
args = p.parse_args()
docs = reenter()
root = Path('outputs/v16_20261108T162135Z/v21')
plan = root/'baseline-score-pilot-v1/distribution.json'
assert subprocess.check_output(['git', 'show', 'HEAD:'+str(plan)]) == plan.read_bytes()
job, = read(plan)['jobs']
refs = sorted(set(job['source_refs']))
if args.action == 'grant':
    assert args.index is not None and 0 <= args.index < len(refs)
    source = refs[args.index]
    account = source.split('/')[0]
    assert account != job['account']
    argv = ['scripts/v21/grant_private_inputs.py', str(plan), str(args.index)]
    receipts = root/'private-grants'
    expected = 'PRIVATE_VIEWERS_VERIFIED'
else:
    source = None
    account = job['account']
    argv = ['scripts/v21/verify_shared_inputs.py', str(plan), account]
    receipts = root/'recipient-verification'
    expected = 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
prior = [path for path in receipts.glob('*/result.json')
         if read(path).get('plan', {}).get('sha256') == sha(plan)
         and read(path).get('status') == expected
         and (read(path).get('ref') == source if source else read(path).get('account') == account)]
assert not prior, 'Use existing verified input receipt'
before = set(receipts.glob('*/result.json'))
progress('PRE-STEP 5e/baseline score private inputs '+args.action+': authority=AUTHORIZATION.md private-sharing interpretation and fix-3; duplicate check=committed unique train-dev pilot, original source versions and collection hashes; account='+account+', GPU=0. Preserve private visibility and all existing IAM bindings. No metric, new job, or audio transfer.')
dest = root/'operations'/('baseline-score-access-'+args.action+'-'+utc().replace(':', ''))
dest.mkdir(parents=True, exist_ok=False)
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home()/'.config/sc203'))
with (dest/'command.log').open('x') as stream:
    run = subprocess.run(['.qa/v15-remote/bin/python', *argv], env=env, stdout=stream, stderr=subprocess.STDOUT)
(dest/'command.redacted.log').write_text((dest/'command.log').read_text().replace(str(Path.home()), '<HOME>'))
created = sorted(set(receipts.glob('*/result.json')) - before)
matches = [path for path in created if read(path).get('plan', {}).get('sha256') == sha(plan)]
assert len(matches) == 1, 'Reconcile original operation before any further call'
receipt = read(matches[0])
ok = run.returncode == 0 and receipt['status'] == expected
result = dict(utc=utc(), action=args.action, account=account, source=source, passed=ok,
              status=receipt['status'], reentry_documents=docs,
              receipt=dict(path=str(matches[0]), sha256=sha(matches[0])), new_jobs=0, metric_calls=0)
(dest/'result.json').write_text(json.dumps(result, indent=2)+'\n')
shutil.copyfile(__file__, dest/'baseline_score_access.py')
paths = [dest/'result.json', dest/'command.redacted.log', dest/'baseline_score_access.py', matches[0].parent]
if not ok:
    with Path('docs/v21/BLOCKED.md').open('a') as stream:
        stream.write('\n## '+utc()+' — baseline score private input access\n\n- Item: '+receipt['status']+'.\n- Evidence: `'+str(dest/'result.json')+'`.\n- Attempts: one bounded access operation, no metric/job.\n- Next alternative: diagnose retained transport; use verified private sources after resolution while Phase R and generation continue.\n- User decision: none for private sharing within the six authorized accounts.\n')
    paths.append('docs/v21/BLOCKED.md')
progress('RESULT 5e/baseline score private inputs '+args.action+': '+result['status']+'; evidence='+str(dest/'result.json'))
checkpoint('v21 baseline score input '+args.action+(' '+str(args.index) if args.index is not None else ''),
    'Finish pilot recipient verification, then submit its unique fixed CPU score owner once; preserve ongoing Phase R and baseline inference jobs.', paths)
print(json.dumps(result), flush=True)
if not ok:
    raise SystemExit(2)
