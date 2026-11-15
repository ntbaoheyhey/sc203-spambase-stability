// Metadata-only audit. Python remains the sole authenticated Kaggle interface.
import {spawnSync} from 'node:child_process';
const source = String.raw`
import json,sys,shutil
from pathlib import Path
from datetime import datetime,timezone
sys.path.insert(0,'scripts/v24')
from kaggle_access import authenticate,quota,output_pages
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
root=Path.cwd()
assert not (root/'STOP').exists() and not (root.parents[1]/'STOP').exists()
assert shutil.disk_usage(root).free>=50_000_000_000
jobs=['a-pilot-lquangnhtt-r1','t5-assets-r2','k1-long-infer-aajayagh-r1']
out=dict(observed_utc=datetime.now(timezone.utc).isoformat(),scope='metadata_only_no_submission_no_cancellation',jobs=[],quotas={})
for owner in ['lquangnhtt','aajayagh']:
    api=authenticate(owner)
    out['quotas'][owner]=quota(api)
    for job in jobs:
        path=root/'outputs/v25/jobs'/job/'manifest.json'
        m=json.loads(path.read_text())
        if m['account']!=owner:continue
        state=api.kernels_status(m['kernel_ref'])
        q=ApiGetKernelRequest();q.user_name,q.kernel_slug=m['kernel_ref'].split('/')
        with api.build_kaggle_client() as client:r=client.kernels.kernels_api_client.get_kernel(q)
        pages=list(output_pages(api,m['kernel_ref']))
        record=dict(job=job,kernel_ref=m['kernel_ref'],status=state.status.name,failure_message=state.failure_message,
            output_files=sum(len(p.files) for p in pages),log_chars=sum(len(p.log or '') for p in pages),
            kernel_id=r.metadata.id,version=r.metadata.current_version_number,private=r.metadata.is_private,
            gpu=r.metadata.enable_gpu,machine_shape=r.metadata.machine_shape,last_run_time=str(r.metadata.last_run_time),
            verified_kernel_session_id=None)
        assert record['private'] and record['gpu']
        m['status']=record['status'];m['last_checked_utc']=out['observed_utc']
        path.write_text(json.dumps(m,indent=2)+'\n')
        out['jobs'].append(record)
        print(json.dumps(record),flush=True)
path=root/'outputs/v25/provenance/queue_a_audit_20261115.json'
path.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(dict(snapshot=str(path),quotas=out['quotas'])),flush=True)
`;
const r = spawnSync('.qa/v15-remote/bin/python', ['-'], {input:source,stdio:['pipe','inherit','inherit']});
process.exit(r.status ?? 1);
