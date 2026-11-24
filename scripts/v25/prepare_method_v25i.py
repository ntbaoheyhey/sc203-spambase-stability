"""Metadata-only packaging for v25i; no local scientific execution."""
import ast,base64,hashlib,json,subprocess,zlib,shutil
from pathlib import Path
from datetime import datetime,timezone
from prepare_t0 import unpack

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    root=Path('outputs/v16_20261108T162135Z/v20b');old=unpack(root/'baseline-score-dev-pilot/run.py')
    access=json.loads(Path('outputs/v25/provenance/method_mount_access.json').read_text())
    available={r['ref'] for r in access['rows'] if r['account']=='lquangnhtt' and r['readable']}
    evidence=json.loads(Path('outputs/v16_20261108T162135Z/v21/baseline-final-v1/analysis.json').read_text())
    metadata=json.loads(old['files']['fgd-dev.json']);indexed={r['id']:r for r in metadata['rows']}
    pins=[];eligible={}
    for pin in evidence['evidence']:
        folder=Path(pin['folder']);ref=json.loads((folder/'submission.json').read_text())['ref'].removeprefix('/code/')
        if ref not in available:continue
        p=folder/'collected/fgd-baseline-scored/result.json';assert sha(p)==pin['result_sha256']
        data=json.loads(p.read_text());pins.append(dict(ref=ref,sha256=sha(p),run_lock_sha256=pin['run_lock_sha256']))
        for r in data['rows']:
            m=indexed[r['sample_id']];assert m['official_split']=='train' and r['source_id']==m['source_id']
            eligible.setdefault(m['source_id'],[]).append(m)
    assert len(eligible)==50
    key=lambda s:hashlib.sha256(('20261115:v25i-method:'+s).encode()).hexdigest()
    sources=sorted(eligible,key=key)
    chosen=[sorted(eligible[s],key=lambda r:key('variant:'+r['id']))[0] for s in sources]
    split=dict(manifest_sha256=old['spec']['manifest_sha256'],prefix='20261115:v25i-method',fit=chosen[:16],dev=chosen[16:40],reserve=chosen[40:],eligible_sources=50,excluded_reason='14 sources belong to sirvesta score kernels not readable from lquang; availability-only selection before pilot outputs',prior_exposure='exploratory fgd-dev aggregate seen')
    sp=Path('outputs/v25/cohorts/method_split_v25i.json')
    if sp.exists():assert json.loads(sp.read_text())==split
    else:sp.write_text(json.dumps(split,indent=2)+'\n')
    gen=[]
    for name in ['baseline-gen-dev-pilot']+[f'baseline-gen-dev{i}-assets' for i in range(1,5)]:
        folder=root/name;p=folder/'collected/fgd-baseline-generated/result.json'
        ref=json.loads((folder/'submission.json').read_text())['ref'].removeprefix('/code/');assert ref in available
        # prior scorer pins the actual generator result bytes
        gen.append(dict(ref=ref,sha256=sha(p)))
    names=['metric_runtime.py','kaggle_runtime.py','evaluate_control_multiple_degs_mass.py','extract_kl_ssim_mass.py','upstream_runtime.py','paired_metrics.py','refine_metrics.py','ablation_metrics.py','codec_worker.py','offline_bootstrap_worker.py','wheels-expected.json','stage_metric_cache.py','metric-cache-manifest.json']
    files={n:old['files'][n] for n in names}
    fad_path=Path('src/sonic_panel/metrics.py');fad_source=fad_path.read_text()
    fad_tree=ast.parse(fad_source)
    files['pinned_fad.py']='import numpy as np\n\n'+'\n\n'.join(ast.get_source_segment(fad_source,n) for n in fad_tree.body if isinstance(n,ast.FunctionDef) and n.name in ['psd_sqrt','frechet_distance'])+'\n'
    for n,p in [('method_v25i_worker.py','scripts/v25/method_v25i_worker.py'),('method_v25i_stats.py','scripts/v25/method_v25i_stats.py'),('runlog.py','src/v25/engine/runlog.py')]:files[n]=Path(p).read_text()
    # Parse params without importing scientific modules.
    tree=ast.parse(files['method_v25i_worker.py']);node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='PARAMS' for t in n.targets))
    params={k.arg:ast.literal_eval(k.value) for k in node.value.keywords}
    for name,s in files.items():
        if name.endswith('.py'):ast.parse(s,filename=name)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    for method,part in [('M02',None),('M03',None),('M05',None),('blend',0),('blend',1)]:
        job='method-'+method.lower()+('' if part is None else '-p'+str(part))+'-r1';folder=Path('outputs/v25/jobs')/job
        if folder.exists():
            prior=json.loads((folder/'manifest.json').read_text());assert prior['status']=='PREPARED' and not prior['start_utc']
            backup=Path('.qa/v25i_prepared_backups')/(job+'-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
            shutil.copytree(folder,backup)
            for p in folder.iterdir():assert p.is_file() and sha(p)==sha(backup/p.name)
        else:folder.mkdir()
        ref='lquangnhtt/sc203-v25-'+job
        spec={k:old['spec'][k] for k in ['metric_pins','metric_sources','visqol','offline_bootstrap','metric_cache_manifest_sha256']}
        spec['offline_bootstrap']=dict(spec['offline_bootstrap'],account='lquangnhtt')
        spec.update(job=job,account='lquangnhtt',kernel_ref=ref,code_commit=commit,method=method,split=split,split_sha256=sha(sp),baseline_pins=pins,generation_pins=gen if method=='M05' else [],params=params,binding=evidence['metric_binding'],rows=split['dev'] if part is None else split['dev'][part::2],source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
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
    from method_v25i_worker import main
    main(b['spec'])
'''.replace('__BLOB__',blob)
        ast.parse(code);(folder/'run.py').write_text(code)
        meta=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'],kernel_sources=[p['ref'] for p in pins]+[p['ref'] for p in spec['generation_pins']]+['lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110'])
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in [sp,Path('docs/v25/PILOTS.md'),Path('docs/v25/learn/METHOD_PILOTS.md'),Path('docs/v25/METHOD_CANDIDATES.md'),Path('outputs/v25/provenance/method_mount_access.json'),fad_path]]
        m=dict(account='lquangnhtt',kernel_ref=ref,code_commit=commit,inputs=inputs,source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=10800,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),result_path='method-pilot/result.json',collect_roots=['method-pilot','runtime-lock.json','offline-bootstrap'],method=method,session_budget_wall_cap_hours=16)
        for n,v in [('manifest.json',m),('kernel-metadata.json',meta)]:(folder/n).write_text(json.dumps(v,indent=2)+'\n')
        print(job,len(spec['rows']),sha(folder/'run.py'))
if __name__=='__main__':main()
