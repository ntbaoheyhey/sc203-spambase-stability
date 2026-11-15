"""Package the precommitted 192-item W1 cohort with existing private inputs."""
import ast
import base64
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_t0 import unpack


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    account = 'aajayagh'; job = 'w1-audio-aajayagh-r1'; ref = account+'/sc203-v25-'+job
    sample = Path('outputs/v25/sample_192.csv'); repeat = Path('outputs/v25/repeats_16.csv')
    for p in [sample, repeat]:
        assert subprocess.check_output(['git','show','HEAD:'+str(p)]) == p.read_bytes()
    rows = list(csv.DictReader(sample.open()))
    assert len(rows) == len({r['source_id'] for r in rows}) == 192
    runtime = Path('outputs/v25/jobs/k0-stage-aajayagh-r1')
    rm = json.loads((runtime/'manifest.json').read_text()); rp = runtime/'collected/k0-stage/result.json'
    assert rm['status'] == 'COMPLETE' and any(x['path'] == str(rp) and x['sha256'] == sha(rp) for x in rm['outputs'])
    old = unpack(Path('outputs/v25/jobs/t0-acceptance-r1/run.py'))
    files = {n:old['files'][n] for n in ['model.py','utils.py','configs/tangoflux_config.yaml',
             'offline_bootstrap_worker.py','wheels-expected.json','kaggle_runtime.py']}
    for n,p in {'core.py':'src/v25/engine/core.py','runlog.py':'src/v25/engine/runlog.py',
                'k0_regeneration_worker.py':'scripts/v25/k0_regeneration_worker.py',
                'w1_audio_worker.py':'scripts/v25/w1_audio_worker.py'}.items(): files[n] = Path(p).read_text()
    for n,s in files.items():
        if n.endswith('.py'): ast.parse(s, filename=n)
    spec = dict(account=account, job=job, kernel_ref=ref, items=rows, n_items=192,
        sample_sha256=sha(sample), repeats_sha256=sha(repeat), runtime_sha256=sha(rp),
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        bootstrap=dict(old['spec']['bootstrap'], account=account))
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code = '''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():
        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(b['spec']['bootstrap'])
    from w1_audio_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code)
    folder = Path('outputs/v25/jobs')/job; folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(code)
    metadata = dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=True,enable_internet=False,
        dataset_sources=sorted({r[k] for r in rows for k in ['clean_ref','input_ref']})+
                        [account+'/sc203-v25-offline-wheels-20261115'], kernel_sources=[rm['kernel_ref']])
    manifest = dict(account=account,kernel_ref=ref,code_commit=spec['code_commit'],
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [sample,repeat,rp]],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
        status='PREPARED',failure_cause=None,timeout_s=3600,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='w1-audio/result.json',
        collect_roots=['w1-audio','runtime-lock.json','offline-bootstrap'])
    for name,value in [('kernel-metadata.json',metadata),('manifest.json',manifest)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_items=192,n_repeats=16,datasets=len(metadata['dataset_sources']))))


if __name__=='__main__': main()
