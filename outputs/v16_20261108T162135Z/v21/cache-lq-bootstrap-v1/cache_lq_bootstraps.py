"""Prepare and verify unchanged offline runtime dry-runs on the shared private cache."""
import argparse
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0]=['scripts/v21','scripts/v20','scripts/v16']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import BASE, pack

ROOT=BASE.parent/'v21'
CACHE=ROOT/'combined-cache-lq-v1'
DEST=ROOT/'cache-lq-bootstrap-v1'

def committed(path):
    assert subprocess.check_output(['git','show','HEAD:'+str(path)])==Path(path).read_bytes(),str(path)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['prepare','verify','submit','finish'])
    p.add_argument('--account')
    args=p.parse_args()
    docs=reenter()
    manifest=read(CACHE/'manifest.json')
    verified=read(CACHE/'verified.json')
    grant=read(CACHE/'grant-verified.json')
    for path in [CACHE/'manifest.json',CACHE/'verified.json',CACHE/'grant-verified.json']:
        committed(path)
    assert verified['status']=='VERIFIED_PRIVATE_CACHE_METADATA'
    assert grant['status']=='PRIVATE_CACHE_VIEWERS_VERIFIED'
    if args.action=='prepare':
        assert not DEST.exists()
        progress('PRE-STEP 5e/shared cache runtime preparation: authority=AUTHORIZATION.md fix-3; duplicate check=earlier sirvesta128-export recipient bundles unsubmitted/parked and no v2 runtime identities; account=none/GPU=0. Same verified model/wheel hashes and scientific runtime; bootstrap only, no inference/audio/metrics.')
        DEST.mkdir()
        prior=ROOT/'cache-bootstrap-preparation-v1/distribution.json'
        committed(prior)
        files={'kaggle_runtime.py':'scripts/v20/kaggle_runtime.py',
            'offline_bootstrap_worker.py':'.qa/v21/scripts/offline_bootstrap_worker.py',
            'stage_metric_cache.py':'.qa/v21/scripts/stage_metric_cache.py',
            'wheels-expected.json':str(ROOT/'offline-wheels-v1/expected.json'),
            'metric-cache-manifest.json':str(ROOT/'metric-cache-v1/manifest.json')}
        jobs=[]
        short={'aajayagh':'aaj','lquangnhtt':'lq','mnhcutephoomaique':'mnh','tietietie':'tiet','vientaifjs':'vien'}
        for old in read(prior)['jobs']:
            original=Path(old['folder'])
            assert not (original/'submission-intent.json').exists()
            spec=copy.deepcopy(read(original/'inputs.json'))
            assert spec['source_hashes']=={name:sha(path) for name,path in files.items()}
            account=old['account']
            spec['expected_shared_dataset']=dict(ref=manifest['dataset'],version=verified['version'],manifest_sha256=sha(CACHE/'manifest.json'))
            entry='from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom stage_metric_cache import main as stage_cache\nstage_cache(bundle["spec"])'
            folder=pack('bootstrap-cache-v2-'+short[account],account,files,entry,spec,
                timeout=3600,datasets=[manifest['dataset']],kernels=[])
            jobs.append(dict(account=account,folder=str(folder),source_refs=[],datasets=[manifest['dataset']],spec_sha256=sha(folder/'spec.json')))
        plan=dict(utc=utc(),status='PREPARED_PRIVATE_DATASET_RUNTIME_DRY_RUNS',jobs=jobs,
            cache_manifest=dict(path=str(CACHE/'manifest.json'),sha256=sha(CACHE/'manifest.json')),
            earlier_unsubmitted_plan=dict(path=str(prior),sha256=sha(prior)),metric_calls=0,model_calls=0,gpu_hours=0)
        (DEST/'distribution.json').write_text(json.dumps(plan,indent=2)+'\n')
        shutil.copyfile(__file__,DEST/'cache_lq_bootstraps.py')
        progress('RESULT 5e/shared private-cache dry-runs prepared for five accounts; earlier inaccessible-kernel bundles remain unsubmitted. Evidence='+str(DEST/'distribution.json'))
        checkpoint('v21 prepare shared private-cache runtime dry-runs',
            'Verify each recipient dataset identity/listing, then submit its unique bootstrap once; retain original Phase R and baseline metric owners.',
            [DEST,*[j['folder'] for j in jobs]])
        print(json.dumps(dict(status=plan['status'],jobs=len(jobs))),flush=True)
        return
    plan=DEST/'distribution.json'
    committed(plan)
    jobs=read(plan)['jobs']
    if args.action=='finish':
        assert not (CACHE/'runtime-verified.json').exists()
        accounts={}
        evidence=[]
        for job in jobs:
            folder=Path(job['folder'])
            receipt=folder/'metadata-collection.json'
            committed(receipt)
            assert read(receipt)['status']=='COMPLETE'
            for pin in read(receipt)['files']:
                assert sha(pin['path'])==pin['sha256']
            result=folder/'collected/offline-bootstrap/result.json'
            mount=folder/'collected/metric-cache-mount-verification.json'
            committed(result); committed(mount)
            runtime=read(result); mounted=read(mount)
            assert runtime['status']=='PASS_OFFLINE_PINNED_BOOTSTRAP' and runtime['target_account']==job['account']
            assert mounted['status']=='VERIFIED_PRIVATE_METRIC_CACHE'
            assert {r['sha256'] for r in mounted['files']}=={r['sha256'] for r in read(ROOT/'metric-cache-v1/manifest.json')['files']}
            accounts[job['account']]=dict(path=str(result),sha256=sha(result))
            evidence.append(dict(path=str(mount),sha256=sha(mount)))
        progress('PRE-STEP 5e/shared runtime closure: authority=AUTHORIZATION.md fix-3; duplicate check=original five bootstrap receipts and exact model/wheel hashes; account=none/GPU=0. Stored receipts only.')
        final=dict(utc=utc(),status='ALL_PRIVATE_CACHE_RUNTIMES_VERIFIED',accounts=accounts,mount_receipts=evidence,
            metric_calls=0,gpu_hours=0)
        (CACHE/'runtime-verified.json').write_text(json.dumps(final,indent=2)+'\n')
        checkpoint('v21 verify five private-cache runtimes',
            'Bind and submit remaining uniquely owned train-dev baseline CPU parts after private original input verification.',[CACHE/'runtime-verified.json'])
        print(json.dumps(dict(status=final['status'],accounts=list(accounts))),flush=True)
        return
    job,=[j for j in jobs if j['account']==args.account]
    folder=Path(job['folder'])
    assert sha(folder/'spec.json')==job['spec_sha256']
    if args.action=='submit':
        proofs=[read(p) for p in (DEST/'access'/args.account).glob('*/result.json')]
        assert any(r['status']=='VERIFIED_PRIVATE_DATASET_RECIPIENT' and r['dataset']==manifest['dataset'] and r['version']==verified['version'] for r in proofs)
        assert not (folder/'submission-intent.json').exists() and not (folder/'submission.json').exists()
        subprocess.run(['python3','-m','py_compile','.qa/v21/scripts/phase_r_operation.py'],check=True)
        subprocess.run(['python3','.qa/v21/scripts/phase_r_operation.py','submit',str(folder),'--next',
            'Poll original Phase R and runtime dry-runs; bind sirvesta128 baseline owners while other runtimes verify. No FGD training gate is open.'],check=True)
        return
    progress('PRE-STEP 5e/shared private-cache recipient verify: authority=AUTHORIZATION.md fix-3 and existing private scope; duplicate check=single original lquangnhtt dataset and committed bootstrap identity; account='+args.account+', CPU/GPU=0. Read-only metadata, no download or metric.')
    dest=DEST/'access'/args.account/utc().replace(':','')
    dest.mkdir(parents=True,exist_ok=False)
    os.environ['KAGGLE_CONFIG_DIR']=str(Path.home()/'.config/sc203')
    from remote_v20c import Session
    from common import redact
    from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetRequest
    result=dict(utc=utc(),account=args.account,dataset=manifest['dataset'],reentry_documents=docs,new_jobs=0,metric_calls=0,downloads=0)
    session=None
    try:
        session=Session(args.account,dest/'transport',{'GetDataset','ListDatasetFiles'},read_only_account_lock=True)
        with session.api.build_kaggle_client() as client:
            req=ApiGetDatasetRequest();req.owner_slug,req.dataset_slug=manifest['dataset'].split('/')
            meta=client.datasets.dataset_api_client.get_dataset(req)
            assert meta.ref==manifest['dataset'] and meta.is_private and meta.current_version_number==verified['version']
            files=session.api.dataset_list_files(manifest['dataset'],page_size=100)
            assert not files.next_page_token
            assert {f.name:f.total_bytes for f in files.dataset_files}=={f['name']:f['bytes'] for f in manifest['files']}
            result.update(status='VERIFIED_PRIVATE_DATASET_RECIPIENT',private=True,version=meta.current_version_number,dataset_id=meta.id)
    except BaseException as exc:
        result.update(status='PARKED_RECIPIENT_DIAGNOSE',error_type=type(exc).__name__,message=redact(str(exc)))
    finally:
        if session is not None:session.close()
    (dest/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    paths=[dest]
    if result['status'].startswith('PARKED'):
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — shared cache recipient '+args.account+' parked\n\n- Item: '+result['status']+'.\n- Evidence: `'+str(dest/'result.json')+'`.\n- Attempts: one metadata/listing attempt; no job or metrics.\n- Next alternative: diagnose saved transport, retry after local lock release if applicable, or retain verified owner-local route.\n- User decision: none for existing six-account private alternatives.\n')
        paths.append('docs/v21/BLOCKED.md')
    progress('RESULT 5e/shared cache recipient '+args.account+': '+result['status']+'; evidence='+str(dest/'result.json'))
    checkpoint('v21 verify shared-cache recipient '+args.account,
        'Continue original Phase R; submit only verified unique runtime dry-runs and preserve immutable baseline ownership.',paths)
    print(json.dumps(dict(status=result['status'],account=args.account)),flush=True)

if __name__=='__main__':
    main()
