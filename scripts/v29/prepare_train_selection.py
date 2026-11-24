"""Package only complete, hashed TRAIN screens; no local scientific evaluation."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib
sys.path[:0]=['scripts/v25']
from prepare_ear_pair import verified


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--attempt',type=int,choices=[1,2],default=1)
    args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free>=50_000_000_000
    models=['htdemucs','scnet_small','melband_kj']
    jobs=['v29-train-htdemucs-r2','v29-train-scnet-small-r1','v29-train-melband-kj-r1']
    cp=Path('outputs/v29/cohorts/train24.json');cohort=json.loads(cp.read_text())
    prereg=Path('docs/v29/PREREG_LOCALISATION.md')
    inputs=[cp,prereg,Path('docs/v29/REQUEST_v29.md'),Path('docs/v29/LEARNING_v29.md'),
        Path('docs/v29/TRAIN_IMPLEMENTATION.md'),Path('scripts/v29/train_selection_worker.py'),
        Path('scripts/v29/prepare_train_selection.py')]
    if args.attempt==2:
        rejected=Path('outputs/v25/jobs/v29-train-selection-r1/manifest.json')
        rejection=json.loads(rejected.read_text())
        assert rejection['status']=='SUBMISSION_REJECTED'
        assert rejection['failure_cause']['invalid_kernels']==['lquangnhtt/sc203-v29-train-melband-kj-r1']
        assert not rejection['failure_cause']['invalid_datasets']
        inputs.append(rejected)
    screens=[];refs=[];metadata_files={}
    for model,job in zip(models,jobs):
        folder=Path('outputs/v25/jobs')/job
        m=json.loads((folder/'manifest.json').read_text())
        proof_path=Path('outputs/v29/provenance')/(model+'_screen_verified.json')
        proof=json.loads(proof_path.read_text());inputs.append(proof_path)
        if m['status']=='COMPLETE':
            p,m,r=verified(job,'v29-train-screen/result.json')
        else:
            # Preserve the platform status. Accept only the independently
            # verified complete worker output, never an incomplete screen.
            assert job=='v29-train-melband-kj-r1'
            assert m['status']=='CANCEL_ACKNOWLEDGED' and m['end_utc']
            assert proof['complete_worker_evidence_accepted'] is True
            assert proof['all_24_records_verified'] is True
            p=folder/'collected/v29-train-screen/result.json'
            r=json.loads(p.read_text())
            ruling=Path('docs/v29/TRAIN_COMPLETION_RULING.md');inputs.append(ruling)
        assert proof['job']==m['kernel_ref'] and proof['result_sha256']==sha(p)
        assert proof['source_ids']==cohort['source_ids']
        for output in m['outputs']:
            assert sha(output['path'])==output['sha256']
        assert any(o['path']==str(p) and o['sha256']==sha(p) for o in m['outputs'])
        assert r['status']=='COMPLETE_V29_TRAIN_SCREEN' and r['separator']==model
        assert r['source_ids']==cohort['source_ids'] and r['cohort_sha256']==sha(cp)
        assert r['prereg_sha256']==sha(prereg) and r['source_hashes']==m['source_hashes']
        envs=[]
        for rank in range(2):
            env=p.parent/f'environment-{rank}.json'
            assert any(o['path']==str(env) and o['sha256']==sha(env) for o in m['outputs'])
            filename=env.name
            if args.attempt==2 and model=='melband_kj':
                filename=f'melband-environment-{rank}.json'
                metadata_files[filename]=env.read_text()
            envs.append(dict(filename=filename,sha256=sha(env)));inputs.append(env)
        inputs.append(p)
        screen=dict(separator=model,kernel_ref=m['kernel_ref'],result_sha256=sha(p),environments=envs,
            platform_status=m['status'],complete_worker_evidence_accepted=proof.get('complete_worker_evidence_accepted',False))
        if args.attempt==2 and model=='melband_kj':
            metadata_files['melband-result.json']=p.read_text()
            screen['metadata_result_file']='melband-result.json'
        else:
            refs.append(m['kernel_ref'])
        screens.append(screen)
    for p in inputs: assert subprocess.check_output(['git','show','HEAD:'+str(p)])==p.read_bytes(),str(p)
    source=Path('scripts/v29/train_selection_worker.py').read_text();ast.parse(source)
    files={'train_selection_worker.py':source,**metadata_files}
    spec=dict(models=models,screens=screens,source_ids=cohort['source_ids'],cohort_sha256=sha(cp),
        prereg_sha256=sha(prereg),source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code=('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
        'if __name__=="__main__":\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():Path(n).write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n'
        '    from train_selection_worker import main\n    main(b["spec"])\n')
    ast.parse(code)
    job=f'v29-train-selection-r{args.attempt}';owner='lquangnhtt';ref=owner+'/sc203-'+job
    assert all(r.startswith(owner+'/') for r in refs)
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    meta=dict(id=ref,title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=refs)
    manifest=dict(account=owner,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],source_hashes=spec['source_hashes'],
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
        status='PREPARED',failure_cause=None,timeout_s=600,attempt=args.attempt,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='v29-train-selection/result.json',collect_roots=['v29-train-selection'],
        source_ids=cohort['source_ids'],phase='train_selection',new_test_compute=False,v29_authority=str(prereg))
    for name,value in [('kernel-metadata.json',meta),('manifest.json',manifest)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,submitted=False,model_calls_local=0)))


if __name__=='__main__':main()
