"""Package W3 pinned CPU scoring, without local scientific calculations."""
import argparse,ast,base64,csv,hashlib,json,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_t0 import unpack


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser();parser.add_argument('phase',choices=['pilot','part'])
    parser.add_argument('--part',type=int,default=0);parser.add_argument('--parts',type=int,default=8)
    parser.add_argument('--attempt',type=int,choices=[1,2,3],default=1);args=parser.parse_args()
    account='aajayagh'
    source=Path('outputs/v25/jobs/w1-audio-aajayagh-r2/collected/w1-audio/result.json')
    parent=json.loads(source.parents[2].joinpath('manifest.json').read_text())
    assert parent['status']=='COMPLETE' and any(o['path']==str(source) and o['sha256']==sha(source) for o in parent['outputs'])
    sample=Path('outputs/v25/sample_192.csv');repeats=Path('outputs/v25/repeats_16.csv')
    with sample.open() as f:rows=list(csv.DictReader(f))
    with repeats.open() as f:repeat_rows=list(csv.DictReader(f))
    assert len(rows)==192 and len(repeat_rows)==16
    if args.phase=='pilot':
        ranked=lambda r:hashlib.sha256(('20261115:W3-pilot:'+r['source_id']).encode()).hexdigest()
        selected=[r for cls in ['vocal','no_vocal'] for r in sorted([r for r in rows if r['vocal_class']==cls],key=ranked)[:2]]
        entries=[dict(item_id=r['sample_id']) for r in selected]
        entries.append(dict(item_id=selected[0]['sample_id'],repeat_id='pilot-independent-repeat'))
        job='w3-score-pilot-r'+str(args.attempt);timeout=7200
    else:
        pilot=Path('outputs/v25/jobs/w3-score-pilot-r1/collected/w3-score/result.json')
        pm=json.loads(pilot.parents[2].joinpath('manifest.json').read_text());pr=json.loads(pilot.read_text())
        assert pm['status']=='COMPLETE' and any(o['path']==str(pilot) and o['sha256']==sha(pilot) for o in pm['outputs'])
        assert pr['repeats_identical'] and pr['n_whole']==25 and pr['n_5s']==150
        assert 0<=args.part<args.parts and args.parts==8
        selected=rows[args.part::args.parts];ids={r['sample_id'] for r in selected}
        entries=[dict(item_id=r['sample_id']) for r in selected]
        entries.extend(dict(item_id=r['sample_id'],repeat_id=r['repeat_id']) for r in repeat_rows if r['sample_id'] in ids)
        job=f'w3-score-p{args.part}-r{args.attempt}';timeout=36000
    ref=account+'/sc203-v25-'+job
    prior=unpack(Path('outputs/v16_20261108T162135Z/v20b/baseline-score-dev-pilot/run.py'))
    names=['metric_runtime.py','kaggle_runtime.py','evaluate_control_multiple_degs_mass.py',
        'extract_kl_ssim_mass.py','upstream_runtime.py','paired_metrics.py','refine_metrics.py',
        'ablation_metrics.py','codec_worker.py','offline_bootstrap_worker.py','wheels-expected.json',
        'stage_metric_cache.py','metric-cache-manifest.json']
    files={n:prior['files'][n] for n in names}
    for n,p in {'w3_score_worker.py':'scripts/v25/w3_score_worker.py',
                'runlog.py':'src/v25/engine/runlog.py','segments.py':'src/v25/toolkit/segments.py'}.items():files[n]=Path(p).read_text()
    for name,s in files.items():
        if name.endswith('.py'):ast.parse(s,filename=name)
    spec={k:prior['spec'][k] for k in ['metric_pins','metric_sources','visqol','offline_bootstrap','metric_cache_manifest_sha256']}
    spec['offline_bootstrap']=dict(spec['offline_bootstrap'],account=account)
    spec.update(job=job,account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        phase=args.phase,entries=entries,w1_sha256=sha(source),sample_sha256=sha(sample),repeats_sha256=sha(repeats),
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    receipt=Path('outputs/v25/provenance/w3_metric_inputs_aajayagh.json');allowed=json.loads(receipt.read_text())
    refs={r['ref'] for r in allowed['rows'] if r['private_verified'] and r['metadata_read']}
    wheels='lquangnhtt/sc203-v21-pinned-metric-wheels-20261110';visqol='lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'
    assert {wheels,visqol}<=refs and not allowed['sharing_changes']
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code='''import base64,json,zlib,sys
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    for n,s in b['files'].items():
        p=Path(n);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
    sys.path.insert(0,str(Path.cwd()))
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(b['spec']['offline_bootstrap'])
    from stage_metric_cache import main as stage
    stage(b['spec'])
    from w3_score_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
    ast.parse(code);folder=Path('outputs/v25/jobs')/job;folder.mkdir(exist_ok=False);(folder/'run.py').write_text(code)
    metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
        is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[wheels],kernel_sources=[parent['kernel_ref'],visqol])
    manifest=dict(account=account,kernel_ref=ref,code_commit=spec['code_commit'],
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [source,sample,repeats,receipt,Path('docs/v25/learn/W3.md')]],
        source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],
        start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=timeout,attempt=args.attempt,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='w3-score/result.json',collect_roots=['w3-score','runtime-lock.json','offline-bootstrap'],
        independent_repeat_scoring=True,labels_produced=0,phase=args.phase)
    for n,v in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
    print(json.dumps(dict(job=job,entries=len(entries),expected_whole=len(entries)*5,expected_5s=len(entries)*30,gpu=False)))


if __name__=='__main__':main()
