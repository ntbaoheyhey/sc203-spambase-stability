"""Read back denied private grant attempts; no permission writes or job calls."""
import json
import os
from pathlib import Path
import shutil
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
plan = base / 'v23/capacity-pareto-access-v1/grant-plan.json'
failures = [p for p in (base / 'v21/private-grants').glob('*/result.json')
            if read(p).get('plan', {}).get('sha256') == sha(plan)
            and read(p).get('status') == 'RECONCILE_BEFORE_FURTHER_WRITES']
assert len(failures) == 2
dest = base / 'v23/capacity-access-readback' / utc().replace(':', '')
dest.mkdir(parents=True)
progress('PRE-STEP v23/denied capacity grant readback: authority=private SC203 distribution/5e/W.6; duplicate check=two original HTTP403 SetIamPolicy receipts, no scorer submission; account=sirvesta128/GPU=0. Read policy only, preserve denied attempts and all bindings; no retry, permission change or scientific request.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
from remote_v20c import Session
from common import redact
from kagglesdk.security.types.iam_service import GetIamPolicyRequest
from kagglesdk.security.types.security_types import KaggleResourceId, KaggleResourceType

session = None
rows = []
try:
    session = Session('sirvesta128', dest / 'transport', {'GetIamPolicy'}, read_only_account_lock=True)
    with session.api.build_kaggle_client() as client:
        for prior in sorted(failures):
            old = read(prior)
            rid = KaggleResourceId()
            rid.type = KaggleResourceType.KAGGLE_RESOURCE_TYPE_KERNELS
            rid.id = old['kernel_id']
            request = GetIamPolicyRequest()
            request.resource_id = rid
            response = client.security.iam_client.get_iam_policy(request).to_dict()
            assert response['owner']['user']['avatar']['userName'] == 'sirvesta128'
            rows.append(dict(prior=dict(path=str(prior), sha256=sha(prior)), ref=old['ref'],
                             unchanged=response == read(prior.parent / 'before.json'), policy=response))
except BaseException as exc:
    rows.append(dict(error_type=type(exc).__name__, message=redact(str(exc)), http_status=getattr(exc, 'status', None)))
finally:
    if session:
        session.close()
record = dict(utc=utc(), status='READ_ONLY_DENIED_GRANT_RECONCILIATION', documents=docs,
              observations=rows, permission_writes=0, new_jobs=0, metric_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — cross-account Pareto capacity route parked\n\n'
        '- Item: original owner sirvesta128 received HTTP403 from SetIamPolicy on both tested original render kernels. Do not repeat unchanged permission writes or submit inaccessible capacity variants.\n'
        '- Evidence: `' + str(dest / 'receipt.json') + '` binds both denied intents and read-only policy reconciliation.\n'
        '- Attempts: two distinct resource grant attempts; zero scorer submissions, metric calls or successful grants claimed.\n'
        '- Next alternative: preserve all five prepared capacity variants unsubmitted; prepare certified original-owner jobs and submit only when sirvesta128 CPU slots free. Continue report infrastructure on other approved accounts.\n'
        '- User decision: none needed for the owner-local continuation; do not make any resource public or interrupt running jobs.\n')
progress('RESULT v23/denied capacity grants reconciled; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 park denied private cross-account capacity route',
           'Keep capacity variants unsubmitted; use original-owner certified scorers after a CPU slot frees. Repair the diagnosed pre-analysis metadata launcher and continue original gates and Pareto monitoring.',
           [dest, 'docs/v21/BLOCKED.md'])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), unchanged=[r.get('unchanged') for r in rows])))
