"""Read original gate dependencies as sirvesta128 after incoming grants."""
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
from remote_v20c import Session
from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
import requests

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
plan = base / 'v23/f0-gate-owner-local-plan-v2/access-plan.json'
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(plan)]) == plan.read_bytes()
job, = read(plan)['jobs']
assert job['account'] == 'sirvesta128'
grants = {}
for path in (base / 'v21/private-grants').glob('*/result.json'):
    item = read(path)
    if item.get('plan', {}).get('sha256') == sha(plan) and item.get('status') == 'PRIVATE_VIEWERS_VERIFIED':
        grants[item['ref']] = dict(path=str(path), sha256=sha(path))
assert set(job['source_refs']) <= set(grants), 'Preserve unfinished original grant controller'
dest = base / 'v23/owner-gate-route-readback' / utc().replace(':', '')
dest.mkdir(parents=True)
progress('PRE-STEP v23/F0 incoming route readback: authority=W.6/5e and existing private sharing; duplicate check=all incoming grants complete, original 38 score owners and both checkpoint identities retained; account=sirvesta128/read-only/GPU=0. Verify recipient private metadata/source/version and dataset identities; mounted byte checks remain in the original Kaggle gate.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
originals = {read(p)['ref'].removeprefix('/code/'): p for p in (base / 'v20b').glob('*/submission.json')}
record = dict(utc=utc(), documents=documents, account=job['account'],
              plan=dict(path=str(plan), sha256=sha(plan)), grants=grants, inputs=[],
              new_jobs=0, metric_calls=0, statistical_calls=0, gpu_hours=0, downloads=0)
original_send = requests.adapters.HTTPAdapter.send
def bounded(adapter, request, **kwargs):
    kwargs['timeout'] = (20, 45)
    return original_send(adapter, request, **kwargs)
requests.adapters.HTTPAdapter.send = bounded
session = None
try:
    session = Session(job['account'], dest / 'transport', {'GetDataset', 'GetKernel'}, read_only_account_lock=True)
    with session.api.build_kaggle_client() as client:
        for ref in job['datasets']:
            query = ApiGetDatasetRequest()
            query.owner_slug, query.dataset_slug = ref.split('/')
            value = client.datasets.dataset_api_client.get_dataset(query)
            assert value.ref == ref and value.is_private
            record['inputs'].append(dict(kind='dataset', ref=ref, id=value.id,
                                         version=value.current_version_number, private=True))
        for ref in job['all_input_refs']:
            assert not Path('STOP').exists()
            path = originals[ref]
            identity, spec = read(path), read(path.with_name('spec.json'))
            query = ApiGetKernelRequest()
            query.user_name, query.kernel_slug = ref.split('/')
            value = client.kernels.kernels_api_client.get_kernel(query)
            assert value.metadata.is_private and value.metadata.current_version_number == identity['version']
            assert hashlib.sha256(value.blob.source.encode()).hexdigest() == spec['script_sha256']
            record['inputs'].append(dict(kind='kernel', ref=ref, id=identity['kernel_id'],
                                         version=identity['version'], script_sha256=spec['script_sha256'], private=True))
    record['status'] = 'PASS_ORIGINAL_OWNER_PRIVATE_GATE_ROUTE'
except BaseException as exc:
    record.update(status='PARKED_OWNER_GATE_ROUTE', error_type=type(exc).__name__,
                  http_status=getattr(exc, 'status', None), message=redact(str(exc)))
finally:
    if session:
        session.close()
    requests.adapters.HTTPAdapter.send = original_send
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
paths = [dest]
if record['status'] != 'PASS_ORIGINAL_OWNER_PRIVATE_GATE_ROUTE':
    blocked = Path('docs/v21/BLOCKED.md')
    with blocked.open('a') as stream:
        stream.write('\n## ' + utc() + ' — incoming gate route readback parked\n\n- Evidence: `' + str(dest / 'receipt.json') + '`.\n- Attempt: one recipient metadata read, no jobs/metrics.\n- Next: diagnose the exact original private dependency; preserve all jobs and grants.\n- User decision: none for authorized private SC203 alternatives.\n')
    paths.append(blocked)
progress('RESULT v23/F0 incoming route readback: ' + record['status'] + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 verify original-owner gate private route',
           'Collect missing terminal original F0 scores; after 19 complete partitions per arm, bind and verify its exact CPU gate inputs, then submit once on sirvesta128. Preserve all seals, thresholds and the original blend chain.', paths)
print(json.dumps(dict(status=record['status'], verified_inputs=len(record['inputs']), receipt=str(dest / 'receipt.json'))), flush=True)
if record['status'] != 'PASS_ORIGINAL_OWNER_PRIVATE_GATE_ROUTE':
    raise SystemExit(2)
