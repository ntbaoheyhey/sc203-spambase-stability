"""Read back immutable private inputs of one prepared F0 gate."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v21','scripts/v20','scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

folder = Path(sys.argv[1])
base = Path('outputs/v16_20261108T162135Z')
assert folder.parent == base/'v20b' and (folder.name == 'blend-parallel-check-v23' or folder.name.startswith('blend-render-') or folder.name.startswith('blend-plan-') or folder.name.startswith('blend-score-'))
documents = reenter()
spec_path = folder/'spec.json'
assert subprocess.check_output(['git','show','HEAD:'+str(spec_path)]) == spec_path.read_bytes()
spec = read(spec_path)
assert spec['account'] in {'aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710'}
assert not spec['gpu'] and not (folder/'submission-intent.json').exists()
dest = base/'v23/parallel-input-access'/utc().replace(':','')
dest.mkdir(parents=True,exist_ok=False)
progress('PRE-STEP v23/Pareto private input readback: authority=V change 2/W.6/5b; duplicate check=committed never-submitted unique transport owner and original immutable inputs; account='+spec['account']+'/GPU=0. No metric, job, audio download or permission write.')
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
from remote_v20c import Session
from common import redact
from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
import requests
original_send = requests.adapters.HTTPAdapter.send
def bounded(adapter, request, **kwargs):
    kwargs['timeout'] = (20,45)
    return original_send(adapter,request,**kwargs)
requests.adapters.HTTPAdapter.send = bounded
originals = {read(p)['ref'].removeprefix('/code/'):p for p in (base/'v20b').glob('*/submission.json')}
record = dict(utc=utc(),account=spec['account'],spec=dict(path=str(spec_path),sha256=sha(spec_path)),
              documents=documents,inputs=[],metrics=0,jobs=0,downloads=0,gpu_hours=0)
session = None
try:
    session = Session(spec['account'],dest/'transport',{'GetDataset','GetKernel'},read_only_account_lock=True)
    with session.api.build_kaggle_client() as client:
        for ref in spec['datasets']:
            req = ApiGetDatasetRequest()
            req.owner_slug,req.dataset_slug = ref.split('/')
            meta = client.datasets.dataset_api_client.get_dataset(req)
            assert meta.ref==ref and meta.is_private
            record['inputs'].append(dict(kind='dataset',ref=ref,status='PRIVATE_METADATA_READ',id=meta.id,version=meta.current_version_number))
        for ref in spec['kernels']:
            identity_path = originals[ref]
            identity = read(identity_path)
            original = read(identity_path.with_name('spec.json'))
            req = ApiGetKernelRequest()
            req.user_name,req.kernel_slug = ref.split('/')
            value = client.kernels.kernels_api_client.get_kernel(req)
            assert value.metadata.is_private and value.metadata.current_version_number==identity['version']
            assert hashlib.sha256(value.blob.source.encode()).hexdigest()==original['script_sha256']
            record['inputs'].append(dict(kind='kernel',ref=ref,status='PRIVATE_VERSION_SOURCE_VERIFIED',
                                         id=identity['kernel_id'],version=identity['version'],sha256=original['script_sha256']))
    record['status']='PRIVATE_PARALLEL_INPUTS_VERIFIED'
except BaseException as exc:
    record.update(status='PARKED_PARALLEL_INPUT_ACCESS',error_type=type(exc).__name__,message=redact(str(exc)), http_status=getattr(exc, 'status', None))
finally:
    if session:
        session.close()
    requests.adapters.HTTPAdapter.send=original_send
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__,dest/Path(__file__).name)
progress('RESULT v23/Pareto private input readback: '+record['status']+'; evidence='+str(dest/'receipt.json'))
checkpoint('v23 verify private inputs '+folder.name,
           'Submit only this verified unique Pareto transport job. Preserve all six serial owners and F0 scorers; no parallel metric call before frozen request ownership.',[dest])
print(json.dumps(dict(status=record['status'],receipt=str(dest/'receipt.json'))),flush=True)
if record['status'] != 'PRIVATE_PARALLEL_INPUTS_VERIFIED':
    raise SystemExit(2)
