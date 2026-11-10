"""Verify the original audio mounts for the four prepared baseline owners."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0,'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('action',choices=['grant','verify'])
parser.add_argument('account')
args = parser.parse_args()
reenter()
root = Path('outputs/v16_20261108T162135Z/v21')
plan = root/'baseline-generation-parts-v2/distribution.json'
jobs = read(plan)['jobs']
job, = [j for j in jobs if j['account'] == args.account]
if args.action == 'grant':
    source, = [ref for ref in job['source_refs'] if ref.split('/')[0] != args.account]
    refs = sorted({ref for j in jobs for ref in j['source_refs']})
    argv = ['scripts/v21/grant_private_inputs.py',str(plan),str(refs.index(source))]
    account = source.split('/')[0]
    receipts = root/'private-grants'
    expected = 'PRIVATE_VIEWERS_VERIFIED'
else:
    argv = ['scripts/v21/verify_shared_inputs.py',str(plan),args.account]
    account = args.account
    receipts = root/'recipient-verification'
    expected = 'RECIPIENT_METADATA_LISTINGS_AND_LOCAL_PINS_VERIFIED'
    prior = [p for p in receipts.glob('*/result.json')
             if read(p).get('account') == account and read(p).get('status') == expected
             and read(p).get('plan',{}).get('sha256') == sha(plan)]
    assert not prior, 'Use original successful verification receipt: '+str(prior)
before = set(receipts.glob('*/result.json'))
progress('PRE-STEP 5e/baseline part audio '+args.action+': authority=AUTHORIZATION.md private-sharing interpretation and fix-3; duplicate check=immutable original audio receipts and unique generation owners; account='+account+', GPU=0. Preserve private versions and bindings; no download or job.')
dest = root/'operations'/('baseline-part-audio-'+args.action+'-'+utc().replace(':',''))
dest.mkdir(parents=True,exist_ok=False)
env = dict(os.environ,KAGGLE_CONFIG_DIR=str(Path.home()/'.config/sc203'))
with (dest/'command.log').open('x') as stream:
    run = subprocess.run(['.qa/v15-remote/bin/python',*argv],env=env,stdout=stream,stderr=subprocess.STDOUT)
(dest/'command.redacted.log').write_text((dest/'command.log').read_text().replace(str(Path.home()),'<HOME>'))
created = sorted(set(receipts.glob('*/result.json'))-before)
matches = [p for p in created if read(p).get('plan',{}).get('sha256') == sha(plan)]
assert len(matches) == 1, 'Inspect original operation before retry'
receipt = read(matches[0])
ok = run.returncode == 0 and receipt['status'] == expected
result = dict(utc=utc(),action=args.action,account=account,recipient=args.account,
    status=receipt['status'],passed=ok,returncode=run.returncode,
    receipt=dict(path=str(matches[0]),sha256=sha(matches[0])),new_jobs=0,downloads=0,gpu_hours=0)
(dest/'result.json').write_text(json.dumps(result,indent=2)+'\n')
paths = [dest/'result.json',dest/'command.redacted.log',matches[0].parent]
if not ok:
    with Path('docs/v21/BLOCKED.md').open('a') as stream:
        stream.write('\n## '+utc()+' — baseline original audio access / '+args.account+'\n\n'
            '- Item: '+args.action+' did not pass.\n- Evidence: `'+str(dest/'result.json')+'`.\n'
            '- Attempts: one bounded operation; no scientific job or transfer.\n'
            '- Next alternative: diagnose retained receipt, retry only after resolution; keep other source owners and Phase R moving.\n'
            '- User decision: none for allowed private access.\n')
    paths.append('docs/v21/BLOCKED.md')
progress('RESULT 5e/baseline part audio '+args.action+' '+args.account+': '+receipt['status']+'; evidence='+str(dest/'result.json'))
checkpoint('v21 baseline part audio '+args.action+' '+args.account,
    'Verify full private model mounts and retain original pilot; launch disjoint baseline generation only after pilot completion and fresh exact-account quota.',paths)
print(json.dumps(result),flush=True)
if not ok: raise SystemExit(2)
