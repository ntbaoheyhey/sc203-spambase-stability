"""Package complete K1 short statistics from two verified private CPU parts."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parts, inputs = [], []
    for part in range(2):
        folder = Path(f'outputs/v25/jobs/k1-score-p{part}-r1')
        manifest = json.loads((folder/'manifest.json').read_text())
        assert manifest['status'] == 'COMPLETE' and manifest['private_verified']
        result = folder/'collected/k1-score/result.json'
        local = {Path(r['path']).name: r for r in manifest['outputs']}
        remote = {Path(r['path']).name: r for r in manifest.get('remote_only_outputs', [])}
        assert sha(result) == local['result.json']['sha256']
        pin = dict(kernel_ref=manifest['kernel_ref'], result_sha256=sha(result))
        for name in ['per_region.jsonl', 'diagnostics.jsonl', 'local_1s.jsonl']:
            entry = local.get(name, remote.get(name))
            assert entry is not None
            if name in local: assert sha(entry['path']) == entry['sha256']
            pin[name+'_sha256'] = entry['sha256']
        parts.append(pin); inputs.append(dict(ref=str(result), sha256=sha(result)))
    cohort = Path('outputs/v25/cohorts/k1_train12.json')
    learn = Path('docs/v25/learn/K1.md'); hypotheses = Path('docs/v25/HYPOTHESES.md')
    inputs.extend(dict(ref=str(p),sha256=sha(p)) for p in [cohort,learn,hypotheses])
    files = {n: Path(p).read_text() for n,p in {
        'k1_synthesis_worker.py':'scripts/v25/k1_synthesis_worker.py',
        'runlog.py':'src/v25/engine/runlog.py'}.items()}
    for name, text in files.items(): ast.parse(text,filename=name)
    job='k1-short-synthesis-r1';account='lquangnhtt';ref=account+'/sc203-v25-'+job
    spec=dict(job=job,account=account,kernel_ref=ref,
        code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        parts=parts,cohort_rows=json.loads(cohort.read_text())['rows'],cohort_sha256=sha(cohort))
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    assert Path('/kaggle/input').exists()
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for name,source in b['files'].items():Path(name).write_text(source)
    sys.path.insert(0,str(Path.cwd()))
    from k1_synthesis_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],
        kernel_sources=[p['kernel_ref'] for p in parts])
    manifest=dict(account=account,kernel_ref=ref,code_commit=spec['code_commit'],inputs=inputs,
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
        status='PREPARED',failure_cause=None,timeout_s=600,attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='k1-synthesis/result.json',
        collect_roots=['k1-synthesis'],scientific_scope='short K1 only; no validated E9 labels or natural long-form claim')
    for name,value in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_items=24,n_sources=12,fixtures=3,gpu=False)))


if __name__=='__main__':main()
