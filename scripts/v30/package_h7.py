"""Metadata-only packaging for the locked, secondary H7 study."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zlib


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def package(job, phase, files, spec, inputs, kernels, result_root, entrypoint, access):
    assert phase in ['environment', 'scoring', 'aggregate']
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    owner = 'hoangan269'; ref = owner + '/sc203-' + job
    cp = Path('outputs/v26/cohorts/k1plus_train64.json')
    prereg = Path('docs/v30/prereg/H7.md')
    pin = Path('outputs/v30/provenance/zimtohrli_source_pin.json')
    ids = spec['source_ids']; cohort = json.loads(cp.read_text())['source_ids']
    assert len(ids) == len(set(ids)) and set(ids) <= set(cohort)
    assert bool(ids) == (phase != 'environment')
    common = [cp, prereg, pin, Path('docs/v30/REQUEST_v30.md'), Path('scripts/v30/package_h7.py')]
    inputs = list(dict.fromkeys(Path(p) for p in [*inputs, *common]))
    for path in inputs:
        assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes(), str(path)
    for name, source in files.items():
        if name.endswith('.py'): ast.parse(source, filename=name)
    commit = subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    spec = dict(spec, job=job, account=owner, kernel_ref=ref, code_commit=commit,
        cohort_sha256=sha(cp), prereg_sha256=sha(prereg), source_pin_sha256=sha(pin),
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code = ('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB='+repr(blob)+'\n'
        'if __name__=="__main__":\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():\n        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n    from '+entrypoint+' import main\n    main(b["spec"])\n')
    ast.parse(code)
    folder = Path('outputs/v25/jobs')/job; folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(code)
    metadata = dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=phase=='environment',
        dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],kernel_sources=kernels)
    manifest = dict(account=owner,kernel_ref=ref,code_commit=commit,
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],source_hashes=spec['source_hashes'],
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
        status='PREPARED',failure_cause=None,timeout_s=43200,attempt=int(job.rsplit('-r',1)[1]),
        created_utc=datetime.now(timezone.utc).isoformat(),source_ids=ids,
        result_path=result_root+'/result.json',collect_roots=[result_root,'runtime-lock.json'],
        study='H7',phase=phase,v30_authority=str(prereg),prereg_sha256=sha(prereg),cohort_sha256=sha(cp),
        data_scope='train64_existing_outputs_secondary' if ids else 'pinned_metric_environment_no_audio',
        new_test_compute=False,audio_access=phase=='scoring',account_pool_input_access=access)
    if job=='v30-h7-environment-r2':
        manifest['previous_failed_ref']='hoangan269/sc203-v30-h7-environment-r1'
        manifest['remedy_number']=1
    for name,value in [('kernel-metadata.json',metadata),('manifest.json',manifest)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,phase=phase,n_sources=len(ids),submitted=False)))
