"""Package exact T6 domain classification on existing Phase R TRAIN cleans."""
import argparse,ast,base64,hashlib,json,subprocess,sys,zlib
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import authenticate,output_pages
from prepare_t0 import unpack
from prepare_ear_pair import verified,sha


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--cohort',choices=['phase_r','fgd_dev'],default='phase_r')
    args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    bindings=Path('outputs/v25/provenance/w5_asset_bindings_v2.json')
    listing=Path('outputs/v25/provenance/w5_remote_listing_v2.json')
    b=json.loads(bindings.read_text());live=json.loads(listing.read_text())
    assert live['status']=='PRIVATE_LISTINGS_COMPLETE' and live['bindings_sha256']==sha(bindings)
    by_source={}
    for item,row in sorted(b['cohorts'][args.cohort].items()):
        assert row['official_split']=='train'
        by_source.setdefault(row['source_id'],dict(source_id=row['source_id'],**row['arms']['C']))
    expected=100 if args.cohort=='phase_r' else 54
    assert len(by_source)==expected
    inventory_path=Path('outputs/v25/cohorts/w5_inventory.json')
    inventory=json.loads(inventory_path.read_text())
    assert set(by_source)==set(inventory['cohorts'][args.cohort]['eligible_sources'])
    assert not set(by_source)&set(inventory['calibration_sources'])
    assert not set(by_source)&set(inventory['protected_reserve_sources'])
    old=unpack(Path('outputs/v25/jobs/t6-vocals-train198-r1/run.py'))
    proof,pm,pr=verified('t6-vocals-train198-r1','v25-vocals/result.json')
    env,_,environment=verified('t6-vocals-train198-r1','v25-vocals/environment.json')
    assert pr['n_sources']==198 and pr['numeric_tests']==4
    model=unpack(Path('outputs/v25/jobs/t5-assets-r2/run.py'))['spec']['demucs_checkpoints']
    assert environment['checkpoints']==model
    files={name:Path(path).read_text() for name,path in {
        'stems.py':'src/v25/toolkit/stems.py','runlog.py':'src/v25/engine/runlog.py',
        'vocal_worker.py':'scripts/v25/vocal_worker.py','test_stems.py':'tests/v25/test_stems.py'}.items()}
    assert files['stems.py']==old['files']['stems.py'] and files['test_stems.py']==old['files']['test_stems.py']
    for n,s in files.items():ast.parse(s,filename=n)
    owners=defaultdict(list)
    for row in by_source.values():owners[row['kernel_ref'].split('/')[0]].append(row)
    import requests
    receipts=[];commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    for owner,rows in sorted(owners.items()):
        refs=sorted({r['kernel_ref'] for r in rows});urls={}
        api=authenticate(owner)
        for ref in refs:
            assert any(r['kernel_ref']==ref and r['private_verified'] and r['all_expected_listed'] for r in live['rows'])
            urls.update({(ref,e.file_name):e.url for page in output_pages(api,ref) for e in page.files})
        def headers(row):
            with requests.get(urls[(row['kernel_ref'],row['path'])],stream=True,timeout=(15,30)) as response:
                assert response.status_code==200, 'Clean header unavailable'
                size=int(response.headers['Content-Length'])
            assert 0<size<20_000_000
            return dict(source_id=row['source_id'],ref=row['kernel_ref']+'/'+row['path'],
                file=Path(row['path']).name,path_suffix=row['path'],sha256=row['sha256'],bytes=size)
        with ThreadPoolExecutor(max_workers=4) as pool:sources=list(pool.map(headers,rows))
        job='w5-domains-'+args.cohort.replace('_','-')+'-'+owner+'-r1';folder=Path('outputs/v25/jobs')/job
        assert not folder.exists(), 'Existing package must be inspected; never duplicate'
        ref=owner+'/sc203-v25-'+job
        spec=dict(job=job,account=owner,kernel_ref=ref,code_commit=commit,split='train',
            sources=sources,rule_sha256=sha('docs/v24/VOCAL_LABELS.md'),
            expected_checkpoints=model,expected_settings=environment['settings'])
        blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
        source='import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
        source+="if __name__=='__main__':\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n"
        source+="    for n,s in b['files'].items():Path(n).write_text(s)\n    sys.path.insert(0,str(Path.cwd()))\n"
        source+="    from vocal_worker import main\n    main(b['spec'])\n"
        ast.parse(source);folder.mkdir();(folder/'run.py').write_text(source)
        metadata=dict(id=ref,title='SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
            is_private=True,enable_gpu=True,enable_internet=True,dataset_sources=[],kernel_sources=refs)
        manifest=dict(account=owner,kernel_ref=ref,code_commit=commit,inputs=[
            dict(ref=str(p),sha256=sha(p)) for p in [bindings,listing,inventory_path,proof,env,Path('docs/v25/learn/W5.md')]],
            source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()},
            script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
            status='PREPARED',failure_cause=None,timeout_s=1800,attempt=1,
            created_utc=datetime.now(timezone.utc).isoformat(),result_path='v25-vocals/result.json',
            collect_roots=['v25-vocals'],source_ids=[r['source_id'] for r in sources],
            budget_scope='mentor W5 domain preparation; separate from Phase A',threshold_fitting=False,
            method_selection=False,reserve_accessed=False,active_gpus=1,allocated_gpus=2)
        for n,v in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
            (folder/n).write_text(json.dumps(v,indent=2)+'\n')
        receipts.append(dict(job=job,owner=owner,n_sources=len(sources),sources=sources))
        print(json.dumps(dict(job=job,n_sources=len(sources),status='PREPARED',mac_audio_bytes=0)),flush=True)
    output=Path('outputs/v25/provenance')/('w5_domain_packages.json' if args.cohort=='phase_r' else 'w5_fgd_domain_packages.json')
    assert not output.exists()
    output.write_text(json.dumps(dict(jobs=receipts,bindings_sha256=sha(bindings),
        cohort=args.cohort,source_count=expected,header_only=True,mac_audio_bytes=0,threshold_fitting=False),indent=2)+'\n')


if __name__=='__main__':
    try:main()
    except Exception as error:
        import traceback
        print('W5_DOMAIN_PACKAGE_FAILED',type(error).__name__,
            str(error) if isinstance(error,AssertionError) else '',
            [(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(error.__traceback__)],flush=True)
        raise SystemExit(1) from None
