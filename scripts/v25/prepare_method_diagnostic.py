"""Package saved-audio diagnostic; metadata and AST only on the Mac."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_t0 import unpack


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    root=Path('outputs/v25/jobs'); frozen=unpack(root/'method-m02-r1/run.py')
    names=['method_v25i_worker.py','runlog.py','offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']
    files={n:frozen['files'][n] for n in names}
    files['method_diagnostic_worker.py']=Path('scripts/v25/method_diagnostic_worker.py').read_text()
    pins=[];inputs=[];method_refs=[]
    for method in ['M02','M03']:
        folder=root/('method-'+method.lower()+'-r1');m=json.loads((folder/'manifest.json').read_text())
        assert m['status']=='COMPLETE'
        other=unpack(folder/'run.py');assert other['files']['method_v25i_worker.py']==files['method_v25i_worker.py']
        assert other['spec']['split_sha256']==frozen['spec']['split_sha256']
        paths={n:folder/'collected/method-pilot'/n for n in ['result.json','per_item.jsonl']}
        for p in paths.values():
            assert any(o['path']==str(p) and o['sha256']==sha(p) for o in m['outputs'])
            inputs.append(dict(ref=str(p),sha256=sha(p)))
        pins.append(dict(method=method,result_sha256=sha(paths['result.json']),table_sha256=sha(paths['per_item.jsonl'])))
        method_refs.append(m['kernel_ref'])
    job='method-diagnostic-r1';ref='lquangnhtt/sc203-v25-'+job
    spec=dict(job=job,account='lquangnhtt',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        baseline_pins=frozen['spec']['baseline_pins'],binding=frozen['spec']['binding'],params=frozen['spec']['params'],
        split_sha256=frozen['spec']['split_sha256'],manifest_sha256=frozen['spec']['split']['manifest_sha256'],
        dev=frozen['spec']['split']['dev'],method_pins=pins,offline_bootstrap=frozen['spec']['offline_bootstrap'],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    for n,s in files.items():
        if n.endswith('.py'):ast.parse(s,filename=n)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(b['spec']['offline_bootstrap'])
    from method_diagnostic_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);folder=root/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    meta=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,
        dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],
        kernel_sources=[p['ref'] for p in spec['baseline_pins']]+method_refs)
    manifest=dict(account='lquangnhtt',kernel_ref=ref,code_commit=spec['code_commit'],inputs=inputs,
        source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
        gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1800,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='method-diagnostic/result.json',
        collect_roots=['method-diagnostic','offline-bootstrap','runtime-lock.json'],exploratory=True,
        additional_cpu_wall_cap_hours=.5,method_total_with_forecast_diagnostic_cap_hours=16+5/60+.5)
    for name,value in [('manifest.json',manifest),('kernel-metadata.json',meta)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(job,manifest['script_sha256'])


if __name__=='__main__':main()
