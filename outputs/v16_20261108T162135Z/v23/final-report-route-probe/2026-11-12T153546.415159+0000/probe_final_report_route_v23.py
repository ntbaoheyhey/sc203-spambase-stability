"""Check access to completed report exports before choosing the report owner."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from common import redact

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
jobs = base / 'v20b'
dest = base / 'v23/final-report-route-probe' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
critical = jobs / 'blend-plan-f0-seals-05-pcm16-v23'
assert read(critical / 'spec.json')['account'] == 'sirvesta128'
assert read(critical / 'summary-collection.json')['status'] == 'COMPLETE'
progress('PRE-STEP v23/final report recipient route: authority=V change2/W.6/5b; '
         'duplicate check=completed immutable original seal exports, no final report submitted; '
         'accounts=cementtttt then owner-local sirvesta128 only if needed/GPU=0. '
         'Read-only private source/version verification; no permission write, job or metric.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
from remote_v20c import Session
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
import requests

original_send = requests.adapters.HTTPAdapter.send
def bounded(adapter, request, **kwargs):
    kwargs['timeout'] = (15, 30)
    return original_send(adapter, request, **kwargs)
requests.adapters.HTTPAdapter.send = bounded
observations = []

def verify(account, folders):
    session = None
    verified = []
    active_ref = None
    try:
        session = Session(account, dest / account / 'transport', {'GetKernel'},
                          read_only_account_lock=True)
        with session.api.build_kaggle_client() as client:
            for folder in folders:
                assert not Path('STOP').exists()
                for path in (folder / 'spec.json', folder / 'submission.json'):
                    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
                spec, identity = read(folder / 'spec.json'), read(folder / 'submission.json')
                active_ref = identity['ref'].removeprefix('/code/')
                request = ApiGetKernelRequest()
                request.user_name, request.kernel_slug = active_ref.split('/')
                result = client.kernels.kernels_api_client.get_kernel(request)
                assert result.metadata.is_private and result.metadata.current_version_number == identity['version'] == 1
                assert hashlib.sha256(result.blob.source.encode()).hexdigest() == spec['script_sha256']
                verified.append(dict(ref=active_ref, kernel_id=identity['kernel_id'], version=1,
                                     script_sha256=spec['script_sha256']))
        item = dict(account=account, status='PRIVATE_ORIGINAL_INPUTS_VERIFIED', inputs=verified)
    except BaseException as exc:
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            raise
        item = dict(account=account, status='READ_UNAVAILABLE', inputs=verified, failed_ref=active_ref,
                    error_type=type(exc).__name__, message=redact(str(exc))[:800],
                    http_status=getattr(exc, 'status', None))
    finally:
        if session:
            session.close()
    observations.append(item)
    print(json.dumps(item), flush=True)
    return item['status'] == 'PRIVATE_ORIGINAL_INPUTS_VERIFIED'

try:
    prior = base / 'v23/final-report-route-probe/2026-11-12T153502.227994+0000'
    denial = read(prior / 'cementtttt/transport/http-3.json')
    assert denial['account'] == 'cementtttt' and denial['http_status'] == 403
    assert denial['endpoint'].endswith('/GetKernel')
    assert read(prior / 'cementtttt/transport/identity.json')['verified_username'] == 'cementtttt'
    observations.append(dict(account='cementtttt', status='REUSE_ORIGINAL_PRIVATE_ACCESS_DENIAL',
                             transport=dict(path=str(prior / 'cementtttt/transport/http-3.json'),
                                            sha256=sha(prior / 'cementtttt/transport/http-3.json')),
                             remote_read_repeated=False))
    cement_access = False
    route = 'cementtttt' if cement_access else None
    if not cement_access:
        folders = [jobs / 'blend-plan-report-metadata-pcm16-v23']
        folders += sorted(p for p in jobs.glob('blend-plan-*-seals-*-v23')
                          if ('-pcm16-' in p.name or p.name.startswith('blend-plan-pareto-seals-'))
                          and (p / 'summary-collection.json').exists()
                          and read(p / 'summary-collection.json')['status'] == 'COMPLETE')
        if verify('sirvesta128', folders):
            route = 'sirvesta128'
finally:
    requests.adapters.HTTPAdapter.send = original_send
record = dict(utc=utc(), documents=documents, observations=observations,
              prospective_owner=route, incomplete_inputs_still_require_verification=True,
              jobs=0, metric_calls=0, statistical_calls=0, permission_writes=0, downloads=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/final report recipient route retained; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 verify prospective final report recipient route',
           'Collect the two original running Pareto owners and finish the last account seal export; '
           'bind the final report to a verified private recipient after complete input availability.', [dest, prior])
