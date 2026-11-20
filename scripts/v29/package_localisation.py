"""Shared metadata-only packaging for committed v29b localisation workers."""
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v25'))
from account_pool import choose_account, ensure_inputs, ready_accounts, c1_guard


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def package(job,phase,files,spec,inputs,kernels,datasets=(),gpu=False,internet=False,
            owner=None,result_root=None,timeout=7200,source_ids=None,attempt=1,previous_failed_ref=None):
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert isinstance(attempt,int) and attempt>=1
    assert (attempt==1 and previous_failed_ref is None) or (attempt>1 and previous_failed_ref)
    assert shutil.disk_usage('.').free>=50_000_000_000
    cohort_path=Path('outputs/v29/cohorts/test60.json')
    selection_path=Path('outputs/v29/provenance/train_selection_residual_v29b.json')
    prereg_path=Path('docs/v29/PREREG_LOCALISATION.md')
    cohort=json.loads(cohort_path.read_text());selection=json.loads(selection_path.read_text())
    assert selection['test_launch_allowed'] is True
    assert selection['test_cohort_sha256']==sha(cohort_path)
    assert selection['prereg_sha256']==sha(prereg_path)
    common=[cohort_path,selection_path,prereg_path,Path('docs/v29/REQUEST_v29b.md'),
        Path('docs/v29/LEARNING_v29.md'),Path('scripts/v29/package_localisation.py'),
        Path('scripts/v25/account_pool.py')]
    inputs=list(dict.fromkeys([Path(p) for p in [*inputs,*common]]))
    for p in inputs:assert subprocess.check_output(['git','show','HEAD:'+str(p)])==p.read_bytes(),str(p)
    for name,source in files.items():
        if name.endswith('.py'):ast.parse(source,filename=name)
    entry=spec.pop('entrypoint')
    spec.update(cohort_sha256=sha(cohort_path),selection_sha256=sha(selection_path),
        prereg_sha256=sha(prereg_path),source_hashes={k:hashlib.sha256(v.encode()).hexdigest() for k,v in files.items()})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code=('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB='+repr(blob)+'\n'
        'if __name__=="__main__":\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():\n        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n    from '+entry+' import main\n    main(b["spec"])\n')
    ast.parse(code)
    if owner is None:owner=choose_account(gpu=gpu)
    c1_guard(owner)
    ref=owner+'/sc203-'+job
    input_access=[]
    if owner in ready_accounts():
        # User-authorized expansion: mount the original pinned private sources.
        input_access=ensure_inputs(owner,kernels=kernels,datasets=datasets)
    shared_metric='lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'
    assert input_access or all(k.startswith(owner+'/') or (phase=='test_scoring' and k==shared_metric)
        for k in kernels),'Cross-owner inputs require verified private access and bootstrap'
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=gpu,enable_internet=internet,dataset_sources=list(datasets),kernel_sources=list(kernels))
    manifest=dict(account=owner,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],source_hashes=spec['source_hashes'],
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
        status='PREPARED',failure_cause=None,timeout_s=timeout,attempt=attempt,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path=result_root+'/result.json',collect_roots=[result_root,'runtime-lock.json'],
        source_ids=source_ids if source_ids is not None else cohort['source_ids'],phase=phase,new_test_compute=True,
        v29_authority=str(prereg_path),cohort_sha256=sha(cohort_path),selection_sha256=sha(selection_path),residual_mode=True,
        account_pool_input_access=input_access,previous_failed_ref=previous_failed_ref)
    for name,value in [('kernel-metadata.json',meta),('manifest.json',manifest)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps({'job':job,'phase':phase,'submitted':False}))
