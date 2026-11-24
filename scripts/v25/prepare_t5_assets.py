"""Lock independent vocal train sources and package C/Cv validation assets."""
import ast
import argparse
import base64
import csv
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_t0 import unpack


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--attempt',type=int,choices=[1,2,3],default=1)
    parser.add_argument('--cohort-kind',choices=['vocal','no_vocal'],default='vocal')
    args=parser.parse_args()
    cohort_path=Path('outputs/v25/cohorts/t5_train40.json' if args.cohort_kind=='vocal' else 'outputs/v25/cohorts/t5_no_vocal40.json')
    stage=Path('outputs/v25/jobs/train-c-batch-r3/collected/train-stage/result.json')
    labels=Path('outputs/v25/jobs/t6-vocals-train198-r1/collected/v25-vocals/vocal_labels.csv')
    assert sha(labels)==json.loads(labels.with_name('result.json').read_text())['labels_sha256']
    k1=json.loads(Path('outputs/v25/cohorts/k1_train12.json').read_text())
    clean={r['source_id']:r for r in json.loads(stage.read_text())['rows'] if r['eligible_for_cohort']}
    prefix='20261115:T5:' if args.cohort_kind=='vocal' else '20261116:T5novocal:'
    rank=lambda r:hashlib.sha256((prefix+r['source_id']).encode()).hexdigest()
    candidates=[r for r in csv.DictReader(labels.open()) if r['vocal_class']==args.cohort_kind and r['source_id'] not in k1['source_ids']]
    selected=sorted(candidates,key=rank)[:40]
    assert len(selected)==40
    items=[]
    for r in selected:
        c=clean[r['source_id']];assert c['C_sha256']==r['clean_sha256']
        items.append(dict(c,stems_file=r['stems_file'],stems_sha256=r['stems_sha256']))
    cohort=dict(status='LOCKED_T5_TRAIN40',seed=20261115,selection='SHA256 rank; vocal T6; excludes K1; no S metrics',
        clean_stage_sha256=sha(stage),labels_sha256=sha(labels),items=items,
        scope='40 vocal sources chosen for E1 coverage; no no-vocal external-validity claim')
    if args.cohort_kind=='no_vocal':
        vocal=json.loads(Path('outputs/v25/cohorts/t5_train40.json').read_text())
        assert not {r['source_id'] for r in items}&{r['source_id'] for r in vocal['items']}
        cohort.update(status='LOCKED_T5_NO_VOCAL40',seed=20261116,
            selection='SHA256 rank 20261116:T5novocal; no_vocal T6; excludes K1/T5vocal; no S metrics',
            scope='40 no-vocal TRAIN sources; separate calibration-domain validation')
    if cohort_path.exists():assert json.loads(cohort_path.read_text())==cohort
    else:cohort_path.write_text(json.dumps(cohort,indent=2)+'\n')
    job=f't5-assets-r{args.attempt}' if args.cohort_kind=='vocal' else f't5-novocal-assets-r{args.attempt}'
    ref='lquangnhtt/sc203-v25-'+job
    folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=True)
    if (folder/'manifest.json').exists():assert json.loads((folder/'manifest.json').read_text())['status']=='PREPARED'
    old=unpack(Path('outputs/v25/jobs/t0-acceptance-r1/run.py'))
    files={n:old['files'][n] for n in ['kaggle_runtime.py']}
    for n,p in {'core.py':'src/v25/engine/core.py','runlog.py':'src/v25/engine/runlog.py','stems.py':'src/v25/toolkit/stems.py',
                'k0_regeneration_worker.py':'scripts/v25/k0_regeneration_worker.py','t5_assets_worker.py':'scripts/v25/t5_assets_worker.py'}.items():files[n]=Path(p).read_text()
    for n,s in files.items():ast.parse(s,filename=n)
    spec=dict(job=job,account='lquangnhtt',kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        items=items,cohort_sha256=sha(cohort_path),clean_stage_sha256=sha(stage),labels_sha256=sha(labels),
        runtime_sha256=sha('outputs/v25/jobs/k0-stage-lquangnhtt-r1/collected/k0-stage/result.json'),wheels=json.loads(old['files']['wheels-expected.json']))
    spec['vocal_class']=args.cohort_kind
    wheel_result=Path('outputs/v25/jobs/analysis-wheels-r1/collected/analysis-wheels/result.json')
    wheel_manifest=json.loads(wheel_result.parents[2].joinpath('manifest.json').read_text())
    assert wheel_manifest['status']=='COMPLETE' and any(o['path']==str(wheel_result) and o['sha256']==sha(wheel_result) for o in wheel_manifest['outputs'])
    receipt=json.loads(Path('outputs/v25/provenance/analysis_wheels_lquangnhtt.json').read_text())
    assert not receipt['error'] and receipt['private_verified']
    spec['analysis_wheels']=json.loads(wheel_result.read_text())
    per_source=labels.with_name('per_source.jsonl')
    pins=[json.loads(line)['checkpoints'] for line in per_source.read_text().splitlines() if line]
    assert pins and all(p==pins[0] for p in pins)
    spec['demucs_checkpoints']=pins[0]
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from t5_assets_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,
        enable_gpu=True,enable_internet=False,dataset_sources=[receipt['ref']],kernel_sources=['lquangnhtt/sc203-v25-train-c-batch-r3',
        'lquangnhtt/sc203-v25-t6-vocals-train198-r1','lquangnhtt/sc203-v25-k0-stage-lquangnhtt-r1'])
    manifest=dict(account='lquangnhtt',kernel_ref=ref,code_commit=spec['code_commit'],inputs=[dict(ref=str(cohort_path),sha256=spec['cohort_sha256'])],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},script_sha256=sha(folder/'run.py'),outputs=[],
        start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=1200,attempt=args.attempt,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path='t5-assets/result.json',collect_roots=['t5-assets','runtime-lock.json'])
    for n,d in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(d,indent=2)+'\n')
    print(json.dumps(dict(job=job,sources=len(items),cohort_sha256=spec['cohort_sha256'])))


if __name__=='__main__':main()
