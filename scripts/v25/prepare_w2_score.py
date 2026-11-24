"""Package W2 only after a hash-verified full TRAIN ear and gate fixtures."""
import argparse
import ast
import base64
import csv
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from prepare_t0 import unpack
from prepare_ear_pair import verified,sha,measurement_hashes
from ear_adoption import review_ear


def main():
    p=argparse.ArgumentParser()
    p.add_argument('code',choices=[f'E{i}' for i in range(1,10)])
    p.add_argument('--part',type=int,required=True)
    p.add_argument('--domain',choices=['vocal','no_vocal'],default='vocal')
    p.add_argument('--stems-job')
    args=p.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert 0<=args.part<8
    test,tm,tr=verified('w2-w4-tests-r1','w2-w4-tests/result.json')
    assert tr['all_pass'] and tr['tests']==10
    assert tm['source_hashes']['w2_w4_stats.py']==sha('scripts/v25/w2_w4_stats.py')
    parent_name='ear-pair-'+args.code.lower()+('-novocal' if args.domain=='no_vocal' else '')+'-v2-r1'
    result,vm,vr=verified(parent_name,'ear-pair/result.json')
    validation,_,ears=verified(parent_name,'ear-pair/validation.json')
    assert vr['n_sources']==40 and vr['official_split']=='train' and not vr['fresh_test_accessed']
    assert vr.get('cohort_kind','vocal')==args.domain
    freeze_path=Path('outputs/v25/provenance/m1_freeze.json')
    freeze=json.loads(freeze_path.read_text())
    assert freeze['milestone']=='M1' and freeze['frozen'] is True
    assert args.code in freeze['adopted_pairs_by_domain'][args.domain]
    assert vr['pair_eligible'] and args.code!='E7'
    assert all(review_ear(ears[n],args.code)['accepted'] for n in ['primary_DSP','ViSQOL_shared_headroom'])
    prior=unpack(Path('outputs/v25/jobs/t0-score-r2/run.py'))
    scorer=unpack(Path('outputs/v25/jobs/w3-score-p0-r1/run.py'))
    files={n:prior['files'][n] for n in ['offline_bootstrap_worker.py','kaggle_runtime.py','wheels-expected.json']}
    for n,path in {'w2_score_worker.py':'scripts/v25/w2_score_worker.py','w2_w4_stats.py':'scripts/v25/w2_w4_stats.py',
                   'artifact_features.py':'src/v25/toolkit/artifact_features.py','detectors.py':'src/v25/toolkit/detectors.py',
                   'ear_transport.py':'src/v25/toolkit/ear_transport.py','align.py':'src/v25/toolkit/align.py',
                   'runlog.py':'src/v25/engine/runlog.py'}.items():
        files[n]=Path(path).read_text()
    detector_hashes=measurement_hashes(result,vm)
    for n in ['artifact_features.py','detectors.py','ear_transport.py']:
        assert hashlib.sha256(files[n].encode()).hexdigest()==detector_hashes[n],'No measurement drift after TRAIN'
    for name,source in files.items():
        if name.endswith('.py'):
            ast.parse(source,filename=name)
    w1,wm,wr=verified('w1-audio-aajayagh-r2','w1-audio/result.json')
    sample_path=Path('outputs/v25/sample_192.csv');repeat_path=Path('outputs/v25/repeats_16.csv')
    with sample_path.open() as f:
        sample=list(csv.DictReader(f))
    with repeat_path.open() as f:
        repeats=list(csv.DictReader(f))
    selected=[r for r in sample if r['vocal_class']==args.domain][args.part::8]
    assert selected
    ids={r['sample_id'] for r in selected}
    entries=[dict(item_id=r['sample_id']) for r in selected]
    entries.extend(dict(item_id=r['sample_id'],repeat_id=r['repeat_id']) for r in repeats if r['sample_id'] in ids)
    owner='aajayagh';job=f'w2-score-{args.code.lower()}-{args.domain.replace("_","")}-p{args.part}-r1'
    ref=owner+'/sc203-v25-'+job;inputs=[test,result,validation,w1,sample_path,repeat_path,freeze_path]
    spec=dict(job=job,account=owner,kernel_ref=ref,code=args.code,
              code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
              entries=entries,sample=sample,w1_sha256=sha(w1),sample_sha256=sha(sample_path),repeats_sha256=sha(repeat_path),
              validation_domains={args.domain:dict(ears=ears,pair_eligible=vr['pair_eligible'],validation_sha256=sha(validation))},
              visqol=scorer['spec']['visqol'],bootstrap=dict(prior['spec']['offline_bootstrap'],account=owner),
              source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    refs=[wm['kernel_ref'],'lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110']
    if args.code in ['E1','E2']:
        assert args.stems_job,'Stem-domain ears require verified W1 stem coverage'
        stem,sm,sr=verified(args.stems_job,'w2-stems/result.json')
        assert sm['account']==owner and sr['w1_sha256']==sha(w1)
        assert sr['n_items']==192 and sr['n_rows']==192*5
        spec['stems_result_sha256']=sha(stem);refs.append(sm['kernel_ref']);inputs.append(stem)
    receipt=Path('outputs/v25/provenance/w3_metric_inputs_aajayagh.json')
    allowed=json.loads(receipt.read_text())
    readable={r['ref'] for r in allowed['rows'] if r['private_verified'] and r['metadata_read']}
    wheels='lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'
    assert {wheels,refs[1]}<=readable and not allowed['sharing_changes']
    inputs.append(receipt)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():Path(n).write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(b['spec']['bootstrap'])
    from w2_score_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(source);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(source)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
                  is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[wheels],kernel_sources=refs)
    manifest=dict(account=owner,kernel_ref=ref,code_commit=spec['code_commit'],
                  inputs=[dict(ref=str(path),sha256=sha(path)) for path in inputs],source_hashes=spec['source_hashes'],
                  script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
                  status='PREPARED',failure_cause=None,timeout_s=43200,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
                  result_path='w2-score/result.json',collect_roots=['w2-score','runtime-lock.json'],
                  code=args.code,domain=args.domain,part=args.part,threshold_fitting=False,method_selection=False)
    for name,data in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/name).write_text(json.dumps(data,indent=2)+'\n')
    print(job,len(entries),'entries; TRAIN-locked; no local science')


if __name__=='__main__':
    main()
