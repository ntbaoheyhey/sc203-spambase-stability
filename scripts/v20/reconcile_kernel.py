"""Read-only reconciliation of an already returned Kaggle notebook identity."""
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0,'scripts/v16')
from common import now,put,sha
from remote import Session
from kaggle_job import IMAGE
folder=Path(sys.argv[1]);spec=json.loads((folder/'spec.json').read_text())
saved=json.loads((folder/'submission.json').read_text());ref=saved['ref'].removeprefix('/code/')
assert ref.startswith(spec['account']+'/') and saved['version']==1
session=Session(spec['account'],folder/'reconciliation',{'GetKernel','GetKernelSessionStatus'},read_only_account_lock=True)
try:
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    req=ApiGetKernelRequest();req.user_name,req.kernel_slug=ref.split('/')
    session.operation='v20_reconcile_existing_kernel'
    with session.api.build_kaggle_client() as c:r=c.kernels.kernels_api_client.get_kernel(req)
    m=r.metadata
    assert m.is_private and not m.enable_gpu and not m.enable_tpu and m.docker_image==IMAGE
    assert hashlib.sha256(r.blob.source.encode()).hexdigest()==spec['script_sha256']
    status=session.api.kernels_status(ref).status.name
    result=dict(utc=now(),ref=ref,status=status,private=True,gpu=False,image=m.docker_image,
        script_sha256=spec['script_sha256'],invalid_prior_kernel_attachments=saved['invalid_kernels'],resubmitted=False)
    put(folder/'reconciliation.json',result);print(json.dumps(result))
finally:session.close()
