"""Metadata-only signing, packaging and private dataset finalization."""
import argparse
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import zlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import ALLOWED,authenticate,output_pages
from prepare_ear_pair import sha,verified
from prepare_t0 import unpack


def write(path,row,private=False):
    path.parent.mkdir(parents=True,exist_ok=True)
    if private:
        fd=os.open(path,os.O_CREAT|os.O_TRUNC|os.O_WRONLY,0o600)
        with os.fdopen(fd,'w') as stream:json.dump(row,stream,indent=2)
    else:path.write_text(json.dumps(row,indent=2)+'\n')


def metadata(api,ref):
    from kagglesdk.datasets.types.dataset_api_service import ApiGetDatasetMetadataRequest
    req=ApiGetDatasetMetadataRequest();req.owner_slug,req.dataset_slug=ref.split('/')
    with api.build_kaggle_client() as client:r=client.datasets.dataset_api_client.get_dataset_metadata(req)
    assert not r.error_message and r.info.is_private
    return r


def new_dataset(api,owner,slug,files,directories=()):
    from kagglesdk.datasets.types.dataset_api_service import ApiCreateDatasetRequest
    req=ApiCreateDatasetRequest();req.owner_slug=owner;req.slug=slug;req.is_private=True
    req.title=('SC203 '+slug.removeprefix('sc203-v25-'))[:50];req.license_name='other'
    assert 6<=len(req.title)<=50
    req.description='Private SC203 mentor inputs; exact source SHA256; no sharing changes.'
    req.files=files;req.directories=list(directories)
    with api.build_kaggle_client() as client:r=client.datasets.dataset_api_client.create_dataset(req)
    assert not r.error, 'Dataset creation rejected: '+str(r.error)[:300]


def file_sizes(api,ref):
    result={};token=None
    while True:
        page=api.kernels_list_files(ref,page_token=token,page_size=200)
        result.update({row.name:row.size for row in page.files})
        if not page.next_page_token:return result
        token=page.next_page_token


def package(owner,job,folder,pins,descriptor_sha,descriptor_ref,assets,*,kernel_slug=None,title=None):
    if kernel_slug is not None:assert kernel_slug.startswith('sc203-') and len(kernel_slug)<=50
    if title is not None:assert 6<=len(title)<=50
    spec=dict(job=job,account=owner,kernel_ref=owner+'/'+(kernel_slug or 'sc203-v25-'+job),pins=pins,descriptor_sha256=descriptor_sha,
              code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
    worker=Path('scripts/v25/mentor_transport_worker.py').read_text();ast.parse(worker)
    spec['worker_sha256']=hashlib.sha256(worker.encode()).hexdigest()
    blob=base64.b64encode(zlib.compress(json.dumps(dict(spec=spec,files={'mentor_transport_worker.py':worker})).encode(),9)).decode()
    source='''import base64,hashlib,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    try:
        b=json.loads(zlib.decompress(base64.b64decode(BLOB)))
        for n,s in b['files'].items():Path(n).write_text(s)
        sys.path.insert(0,str(Path.cwd()))
        from mentor_transport_worker import main
        main(b['spec'])
    except Exception as error:
        import traceback
        print('MENTOR_TRANSPORT_FAILED',type(error).__name__,
            str(error) if isinstance(error,AssertionError) else '',
            [(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(error.__traceback__)],flush=True)
        raise SystemExit(1) from None
'''.replace('__BLOB__',blob)
    ast.parse(source);folder.mkdir();(folder/'run.py').write_text(source)
    meta=dict(id=spec['kernel_ref'],title=title or 'SC203 v25 '+job,code_file='run.py',language='python',kernel_type='script',
              is_private=True,enable_gpu=False,enable_internet=True,dataset_sources=[descriptor_ref],kernel_sources=[])
    manifest=dict(account=owner,kernel_ref=spec['kernel_ref'],code_commit=spec['code_commit'],
        inputs=[dict(ref=str(assets),sha256=sha(assets)),dict(ref='docs/v25/learn/MENTOR_TRANSPORT.md',sha256=sha('docs/v25/learn/MENTOR_TRANSPORT.md'))],
        source_hashes={'mentor_transport_worker.py':spec['worker_sha256']},script_sha256=sha(folder/'run.py'),
        outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=7200,attempt=int(job.rsplit('-r',1)[1]),created_utc=datetime.now(timezone.utc).isoformat(),result_path='mentor-transport/result.json',
        collect_roots=['mentor-transport'],collect_paths=['mentor-transport/result.json','mentor-transport/files.jsonl'],
        transport_scope='mentor only; not Phase A staging',n_files=len(pins),total_bytes=sum(p['bytes'] for p in pins))
    write(folder/'kernel-metadata.json',meta);write(folder/'manifest.json',manifest)
    print(job,'PREPARED',len(pins),manifest['total_bytes'])


def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['prepare','recover','finalize'])
    parser.add_argument('--account',choices=sorted(ALLOWED-{'aajayagh','lquangnhtt'}),required=True)
    parser.add_argument('--kind',choices=['basic','asr','w3','novocal','muted'],default='basic')
    parser.add_argument('--attempt',type=int,choices=[1,2,3],default=1);args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    owner=args.account;label='mentor-'+args.kind+'-'+owner+'-r1'
    job='transport-'+label.removesuffix('r1')+'r'+str(args.attempt);folder=Path('outputs/v25/jobs')/job
    private=Path('.qa/v25j/private')/(label+'.json')
    receipt=Path('outputs/v25/provenance')/(label+'.json')
    extra = {}
    if args.kind=='muted':
        plan_path=Path('outputs/v25/cohorts/e2m_full_plan.json')
        plan=json.loads(plan_path.read_text())
        assert plan['status']=='LOCKED_BEFORE_FULL' and not plan['selection_by_quality']
        selected_sources={sid for shard in plan['shards'] if shard['account']==owner for sid in shard['source_ids']}
        assert selected_sources and not selected_sources.intersection(plan['pilot_source_ids'])
        extra=dict(kernel_slug='sc203-e2m-transfer-r'+str(args.attempt),title='SC203 E2m asset transfer r'+str(args.attempt))
    def package_selected(pins,descriptor_sha,descriptor_ref,assets):
        package(owner,job,folder,pins,descriptor_sha,descriptor_ref,assets,**extra)
        if args.kind=='muted':
            manifest=json.loads((folder/'manifest.json').read_text())
            manifest['inputs'].extend(dict(ref=str(p),sha256=sha(p)) for p in
                [plan_path,Path('docs/v25/learn/MUTED_INSTRUMENT.md')])
            manifest['e2m_plan_sha256']=sha(plan_path)
            write(folder/'manifest.json',manifest)
    from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest,ApiBlobType
    from kagglesdk.datasets.types.dataset_api_service import ApiDatasetNewFile,ApiUploadDirectoryInfo
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    header_session=requests.Session()
    header_session.mount('https://',HTTPAdapter(max_retries=Retry(total=3,connect=3,read=3,
        backoff_factor=1,status_forcelist=[408,429,500,502,503,504],allowed_methods=['GET'])))
    if args.action=='recover':
        import contextlib,io
        state=json.loads(private.read_text());api=authenticate(owner);metadata(api,state['descriptor_ref'])
        assert not folder.exists()
        target=private.parent/(label+'-descriptor');target.mkdir(exist_ok=True,mode=0o700)
        with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
            api.dataset_download_file(state['descriptor_ref'],'transport-descriptor.json',path=str(target),quiet=True)
        path=target/'transport-descriptor.json';path.chmod(0o600)
        assert path.stat().st_size<1_000_000 and sha(path)==state['descriptor_sha256']
        descriptor=json.loads(path.read_text());assert descriptor['owner']==owner
        asset_job='t5-novocal-assets-r1' if args.kind=='novocal' else 't5-assets-r2'
        assets,_,_=verified('w1-audio-aajayagh-r2','w1-audio/result.json') if args.kind=='w3' else verified(asset_job,'t5-assets/result.json')
        package_selected(descriptor['pins'],state['descriptor_sha256'],state['descriptor_ref'],assets)
        return
    if args.action=='finalize':
        proof,manifest,result=verified(job,'mentor-transport/result.json')
        state=json.loads(private.read_text());spec=unpack(folder/'run.py')['spec']
        assert result['n_files']==len(spec['pins']) and result['descriptor_sha256']==spec['descriptor_sha256']
        assert result['files']==[dict(**p,uploaded=True) for p in spec['pins']]
        api=authenticate(owner);ref=owner+'/'+state['target_slug']
        if not receipt.exists():
            tree={'files':[],'directories':{}}
            for pin,token in zip(spec['pins'],state['tokens'],strict=True):
                node=tree
                for part in Path(pin['path']).parts[:-1]:node=node['directories'].setdefault(part,{'files':[],'directories':{}})
                file=ApiDatasetNewFile();file.token=token;node['files'].append(file)
            def dirs(node):
                result=[]
                for name,child in node['directories'].items():
                    d=ApiUploadDirectoryInfo();d.name=name;d.files=child['files'];d.directories=dirs(child);result.append(d)
                return result
            record=dict(ref=ref,owner=owner,kind=args.kind,state='CREATE_INTENT',private_verified=False,
                        transport_job=job,transport_result_sha256=sha(proof),pins=spec['pins'],
                        observed_utc=datetime.now(timezone.utc).isoformat(),sharing_changes=False,mac_audio_bytes=0,mac_model_bytes=0)
            write(receipt,record)
            new_dataset(api,owner,state['target_slug'],tree['files'],dirs(tree))
        record=json.loads(receipt.read_text());metadata(api,ref)
        record.update(private_verified=True,state='PRIVATE_VERIFIED');write(receipt,record)
        print(ref,'PRIVATE_VERIFIED',len(spec['pins']));return
    assert not folder.exists() and not private.exists(), 'Inspect existing intent; do not duplicate transport'
    if args.kind=='w3':
        assets,parent,data=verified('w1-audio-aajayagh-r2','w1-audio/result.json')
        bundle=unpack(Path('outputs/v25/jobs/w3-score-p5-r1/run.py'))
        selected=set()
        for part in [5,6,7]:
            original=Path('outputs/v25/jobs')/('w3-score-p'+str(part)+'-r1')
            assert json.loads((original/'manifest.json').read_text())['status']=='PREPARED'
            selected.update(r['item_id'] for r in unpack(original/'run.py')['spec']['entries'])
        assert len(selected)==72
        pinmap={str(Path('w1-audio')/pin['file']):pin['sha256'] for r in data['rows']
            if r['item_id'] in selected for pin in r['arms'].values()}
        assert len(pinmap)==360
        pinmap['w1-audio/result.json']=sha(assets)
    else:
        assets,parent,data=verified('t5-novocal-assets-r1' if args.kind=='novocal' else 't5-assets-r2','t5-assets/result.json')
        bundle=unpack(Path('outputs/v25/jobs/ear-pair-e3-v2-r1/run.py'))
        roles=['C','Cv'] if args.kind in ['basic','muted'] else ['C_stems','Cv_stems']
        if args.kind=='novocal':
            cohort=Path('outputs/v25/cohorts/t5_no_vocal40.json')
            assert data['cohort_sha256']==sha(cohort) and data['n_sources']==40
            roles=['C','Cv','C_stems','Cv_stems']
        pinmap={str(Path('t5-assets')/r[role+'_file']):r[role+'_sha256']
                for r in data['rows'] if args.kind!='muted' or r['source_id'] in selected_sources for role in roles}
        pinmap['t5-assets/result.json']=sha(assets)
    # Read all source lists before authenticating target; Kaggle API is a singleton.
    api=authenticate(parent['account']);sources=[]
    for ref,mapping in [(parent['kernel_ref'],pinmap),
        ('lquangnhtt/sc203-v20-visqol-setup-2-localefix-20261110',
         {'visqol-build/visqol':bundle['spec']['visqol']['binary_sha256'],
          'visqol-build/libsvm_nu_svr_model.txt':bundle['spec']['visqol']['model_sha256'],
          'visqol-build/result.json':None})]:
        entries={e.file_name:e.url for page in output_pages(api,ref) for e in page.files}
        for path,digest in mapping.items():
            assert path in entries
            if digest is None:
                response=requests.get(entries[path],timeout=30);response.raise_for_status()
                assert len(response.content)<100000 and json.loads(response.content)['status']=='PASS'
                digest=hashlib.sha256(response.content).hexdigest()
            sources.append(dict(source_ref=ref,path=path,sha256=digest,get=entries[path]))
    if args.kind=='muted':
        muted=unpack(Path('outputs/v25/jobs/ear-pair-e2m-pilot-r2/run.py'))['spec']
        assert plan['assets_sha256']==sha(assets)
        models,mm,_=verified('t6-vocals-train198-r1','v25-vocals/environment.json')
        entries={e.file_name:e.url for page in output_pages(api,mm['kernel_ref']) for e in page.files}
        for pin in muted['demucs_checkpoints']:
            paths=[path for path in entries if Path(path).name==pin['file']]
            assert len(paths)==1
            path=paths[0]
            sources.append(dict(source_ref=mm['kernel_ref'],path=path,sha256=pin['sha256'],get=entries[path]))
        wp,wm,wheels=verified('analysis-wheels-r1','analysis-wheels/result.json')
        assert wheels==muted['analysis_wheels']
        entries={e.file_name:e.url for page in output_pages(api,wm['kernel_ref']) for e in page.files}
        path='analysis-wheels/analysis-wheels.bin'
        sources.append(dict(source_ref=wm['kernel_ref'],path=path,sha256=wheels['archive_sha256'],get=entries[path]))
    if args.kind=='asr':
        models,mm,model=verified('machine-assets-r1','machine-assets/result.json')
        assert mm['account']==parent['account']
        entries={e.file_name:e.url for page in output_pages(api,mm['kernel_ref']) for e in page.files}
        mapping={'machine-assets/'+r['path']:r['sha256'] for r in model['files'] if r['role']=='whisper'}
        mapping['machine-assets/result.json']=sha(models)
        for path,digest in mapping.items():sources.append(dict(source_ref=mm['kernel_ref'],path=path,sha256=digest,get=entries[path]))
    # Signed GET URLs reject HEAD; request headers and close without reading a body.
    # kernels_list_files flattens paths and reports rounded sizes, so it is insufficient.
    for row in sources:
        with header_session.get(row['get'],stream=True,timeout=(30,30)) as response:
            assert response.status_code==200,'Header HTTP '+str(response.status_code)
            row['bytes']=int(response.headers['Content-Length'])
        assert 0<row['bytes']<2_000_000_000
    pins=[{k:v for k,v in row.items() if k!='get'} for row in sources]
    api=authenticate(owner);urls=[];tokens=[]
    target_slug='sc203-v25-mentor-'+args.kind+'-assets-r1'
    for row in sources:
        req=ApiStartBlobUploadRequest();req.type=ApiBlobType.DATASET;req.name=Path(row['path']).name;req.content_length=row['bytes']
        with api.build_kaggle_client() as client:target=client.blobs.blob_api_client.start_blob_upload(req)
        urls.append(dict(get=row['get'],put=target.create_url));tokens.append(target.token)
    descriptor=dict(owner=owner,pins=pins,urls=urls);body=json.dumps(descriptor,sort_keys=True).encode()
    descriptor_sha=hashlib.sha256(body).hexdigest();descriptor_slug='sc203-v25-'+label+'-descriptor'
    private_body=private.parent/(label+'-descriptor')/'transport-descriptor.json'
    private_body.parent.mkdir(exist_ok=True,mode=0o700)
    fd=os.open(private_body,os.O_CREAT|os.O_TRUNC|os.O_WRONLY,0o600)
    with os.fdopen(fd,'wb') as stream:stream.write(body)
    assert sha(private_body)==descriptor_sha
    write(private,dict(owner=owner,target_slug=target_slug,tokens=tokens,descriptor_sha256=descriptor_sha,
                      descriptor_ref=owner+'/'+descriptor_slug,state='DESCRIPTOR_CREATE_INTENT'),private=True)
    req=ApiStartBlobUploadRequest();req.type=ApiBlobType.DATASET;req.name='transport-descriptor.json';req.content_length=len(body)
    with api.build_kaggle_client() as client:target=client.blobs.blob_api_client.start_blob_upload(req)
    response=requests.put(target.create_url,data=body,headers={'Content-Length':str(len(body))},timeout=60)
    assert response.status_code in [200,201]
    file=ApiDatasetNewFile();file.token=target.token
    new_dataset(api,owner,descriptor_slug,[file]);metadata(api,owner+'/'+descriptor_slug)
    package_selected(pins,descriptor_sha,owner+'/'+descriptor_slug,assets)


if __name__=='__main__':
    try:main()
    except Exception as error:
        import traceback
        print('MENTOR_TRANSPORT_ORCHESTRATION_FAILED',type(error).__name__,
              str(error) if isinstance(error,AssertionError) else '',
              'HTTP',getattr(getattr(error,'response',None),'status_code',None),
              'frames',[(Path(f.filename).name,f.lineno,f.name) for f in traceback.extract_tb(error.__traceback__)],flush=True)
        raise SystemExit(1) from None
