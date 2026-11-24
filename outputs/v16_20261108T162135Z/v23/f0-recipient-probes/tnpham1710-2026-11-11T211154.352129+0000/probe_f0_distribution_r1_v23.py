"""Read private F0 dependency metadata under one approved recipient profile."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

account = sys.argv[1]
assert account in {'aajayagh', 'mnhcutephoomaique', 'sirvesta128', 'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710'}
documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/f0-recipient-probes' / (account + '-' + utc().replace(':', ''))
dest.mkdir(parents=True, exist_ok=False)
prepared = base / 'v23/dft-final-render-binding-v1/receipt.json'
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(prepared)]) == prepared.read_bytes()
folders = [Path(j['folder']) for j in read(prepared)['jobs'][1:]]
fgd_prepared = base / 'v23/fgd-final-render-binding-v1/receipt.json'
assert subprocess.check_output(['git', 'show', 'HEAD:' + str(fgd_prepared)]) == fgd_prepared.read_bytes()
folders += [Path(j['folder']) for j in read(fgd_prepared)['jobs'][1:]]
specs = [read(folder / 'spec.json') for folder in folders]
datasets = sorted({ref for spec in specs for ref in spec['datasets']})
kernels = sorted({ref for spec in specs for ref in spec['kernels']})
originals = {read(p)['ref'].removeprefix('/code/'): p for p in (base / 'v20b').glob('*/submission.json')}
progress('PRE-STEP v23/F0 recipient probe: authority=W.6 eight-profile distribution and 5b; '
         'duplicate check=read-only dependency access, no original jobs changed; account=' + account +
         '/quota=0 GPU. Verify private metadata/source versions before any new recipient bundle; '
         'no download, publication, model, metric, or training.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
from remote_v20c import Session
from common import redact
from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
import requests
send = requests.adapters.HTTPAdapter.send
def bounded(adapter, request, **kwargs):
    kwargs['timeout'] = (20, 45)
    return send(adapter, request, **kwargs)
requests.adapters.HTTPAdapter.send = bounded
session = None
record = dict(utc=utc(), account=account, documents=documents, datasets=[], kernels=[],
              jobs=0, downloads=0, gpu_hours=0, metric_calls=0,
              prepared=dict(path=str(prepared), sha256=sha(prepared)),
              fgd_prepared=dict(path=str(fgd_prepared), sha256=sha(fgd_prepared)))
try:
    session = Session(account, dest / 'transport', {'GetDataset', 'GetKernel'}, read_only_account_lock=True)
    with session.api.build_kaggle_client() as client:
        for ref in datasets:
            row = dict(ref=ref)
            record['active_dependency'] = ref
            session.operation = 'v23_private_dependency_' + ref
            try:
                query = ApiGetDatasetRequest()
                query.owner_slug, query.dataset_slug = ref.split('/')
                meta = client.datasets.dataset_api_client.get_dataset(query)
                assert meta.ref == ref and meta.is_private
                row.update(status='PRIVATE_METADATA_READ', id=meta.id, version=meta.current_version_number)
            except Exception as exc:
                row.update(status='ACCESS_UNVERIFIED', error_type=type(exc).__name__,
                           http_status=getattr(exc, 'status', None), message=redact(str(exc)))
            record['datasets'].append(row)
        for ref in kernels:
            row = dict(ref=ref)
            record['active_dependency'] = ref
            session.operation = 'v23_private_dependency_' + ref
            try:
                original = originals[ref]
                identity = read(original)
                source = read(original.with_name('spec.json'))
                query = ApiGetKernelRequest()
                query.user_name, query.kernel_slug = ref.split('/')
                value = client.kernels.kernels_api_client.get_kernel(query)
                assert value.metadata.is_private and value.metadata.current_version_number == identity['version']
                assert hashlib.sha256(value.blob.source.encode()).hexdigest() == source['script_sha256']
                row.update(status='PRIVATE_VERSION_AND_SOURCE_READ', id=identity['kernel_id'],
                           version=identity['version'], source_sha256=source['script_sha256'],
                           original_submission=dict(path=str(original), sha256=sha(original)))
            except Exception as exc:
                row.update(status='ACCESS_UNVERIFIED', error_type=type(exc).__name__,
                           http_status=getattr(exc, 'status', None), message=redact(str(exc)))
            record['kernels'].append(row)
    record['status'] = 'PRIVATE_DEPENDENCY_METADATA_READ' if all(
        row['status'].startswith('PRIVATE_') for row in record['datasets'] + record['kernels']) else 'RECIPIENT_DEPENDENCIES_PARTLY_PARKED'
except BaseException as exc:
    record.update(status='RECIPIENT_PROBE_PARKED', error_type=type(exc).__name__, message=redact(str(exc)))
finally:
    if session:
        session.close()
    requests.adapters.HTTPAdapter.send = send
record['mounted_byte_verification'] = 'Still required on Kaggle before scientific use'
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/F0 recipient probe: ' + account + ' ' + record['status'] + '; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 inspect private F0 recipient ' + account,
           'Use verified private recipient assets to distribute only unsubmitted dev partitions. '
           'Keep original first DFT render and FGD CPU training; complete gate scoring on Kaggle only.', [dest])
print(json.dumps(dict(account=account, status=record['status'], receipt=str(dest / 'receipt.json'),
    blocked=[row['ref'] for row in record['datasets'] + record['kernels'] if row['status'] == 'ACCESS_UNVERIFIED'])), flush=True)
