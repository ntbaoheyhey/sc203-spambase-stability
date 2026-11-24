"""Copy only missing W5 pins with the verified Kaggle transport worker."""
import argparse,hashlib,json,os,shutil,sys
from datetime import datetime,timezone
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import ALLOWED,authenticate,output_pages
from prepare_mentor_transport import write,metadata,new_dataset,package
from prepare_ear_pair import sha,verified
from prepare_t0 import unpack
from dispatch_io import read_status


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['prepare','recover','finalize'])
    p.add_argument('--account',choices=sorted(ALLOWED),required=True)
    p.add_argument('--attempt',type=int,choices=[1,2,3],default=1);a=p.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free>=50_000_000_000
    owner=a.account;job='transport-mentor-w5-assets-'+owner+'-r'+str(a.attempt)
    folder=Path('outputs/v25/jobs')/job;label='w5-assets-'+owner+'-r1'
    private=Path('.qa/v25j/private')/(label+'.json')
    receipt=Path('outputs/v25/provenance')/(label+'.json')
    route_path=Path('outputs/v25/provenance/w5_routing.json')
    routes=json.loads(route_path.read_text());route=routes['owners'][owner]
    assert routes['status']=='ROUTING_ONLY_NOT_TRANSFERRED' and route['transfer_pins']
    assert not routes['reserve_accessed'] and not routes['audio_accessed']
    for item in routes['inputs']:assert sha(item['ref'])==item['sha256']
    proof,pm,result=verified('transport-mentor-novocal-cementtttt-r1','mentor-transport/result.json')
    assert result['status']=='COMPLETE_MENTOR_TRANSPORT' and result['n_files']==164
    assert pm['source_hashes']['mentor_transport_worker.py']==sha('scripts/v25/mentor_transport_worker.py')
    from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest,ApiBlobType
    from kagglesdk.datasets.types.dataset_api_service import ApiDatasetNewFile,ApiUploadDirectoryInfo
    if a.action=='finalize':
        output,manifest,completed=verified(job,'mentor-transport/result.json')
        state=json.loads(private.read_text());spec=unpack(folder/'run.py')['spec']
        assert state['routing_sha256']==sha(route_path)
        assert completed['n_files']==len(spec['pins'])==len(route['transfer_pins'])
        assert completed['descriptor_sha256']==spec['descriptor_sha256']
        assert completed['files']==[dict(**r,uploaded=True) for r in spec['pins']]
        assert completed['mac_audio_bytes']==completed['mac_model_bytes']==0
        api=authenticate(owner);ref=owner+'/'+state['target_slug']
        if not receipt.exists():
            files=[]
            for token in state['tokens']:
                entry=ApiDatasetNewFile();entry.token=token;files.append(entry)
            directory=ApiUploadDirectoryInfo();directory.name='w5-assets';directory.files=files;directory.directories=[]
            record=dict(ref=ref,owner=owner,kind='w5assets',state='CREATE_INTENT',private_verified=False,
                transport_job=job,transport_result_sha256=sha(output),pins=spec['pins'],routing_sha256=sha(route_path),
                observed_utc=datetime.now(timezone.utc).isoformat(),sharing_changes=False,mac_audio_bytes=0,mac_model_bytes=0)
            write(receipt,record);new_dataset(api,owner,state['target_slug'],[],[directory])
        record=json.loads(receipt.read_text());metadata(api,ref)
        record.update(private_verified=True,state='PRIVATE_VERIFIED');write(receipt,record)
        print(json.dumps(dict(ref=ref,state='PRIVATE_VERIFIED',n_files=len(spec['pins']))),flush=True);return
    def package_ready(state):
        assert not folder.exists() and state['routing_sha256']==sha(route_path)
        api=authenticate(owner);metadata(api,state['descriptor_ref'])
        package(owner,job,folder,state['pins'],state['descriptor_sha256'],state['descriptor_ref'],route_path,
            kernel_slug='sc203-w5-assets-transfer-r'+str(a.attempt),title='SC203 W5 asset transfer r'+str(a.attempt))
        manifest=json.loads((folder/'manifest.json').read_text())
        manifest['inputs'].extend(dict(ref=str(q),sha256=sha(q)) for q in [proof,Path('docs/v25/learn/W5_TRANSPORT.md')])
        manifest['routing_sha256']=sha(route_path)
        write(folder/'manifest.json',manifest)
    if a.action=='recover':
        package_ready(json.loads(private.read_text()));return
    assert not folder.exists() and not private.exists(),'Existing intent: inspect/recover; never create twice'
    active=0
    for path in Path('outputs/v25/jobs').glob('*/manifest.json'):
        m=json.loads(path.read_text())
        if m['account']!=owner or m['status'] not in ['SUBMITTED','SUBMITTING','QUEUED','RUNNING','CANCEL_REQUESTED']:continue
        if json.loads(path.with_name('kernel-metadata.json').read_text())['enable_gpu']:continue
        if read_status(owner,m['kernel_ref']) in ['SUBMITTED','SUBMITTING','QUEUED','RUNNING','CANCEL_REQUESTED']:active+=1
    assert active<5,'Wait for target CPU capacity before creating expiring descriptors'
    selected=sorted(route['transfer_pins'].values(),key=lambda r:(r['source_ref'],r['source_path']))
    sources=[]
    import requests
    # Account authentication is global: finish each source owner before switching.
    for source_owner in sorted({r['source_ref'].split('/')[0] for r in selected}):
        assert source_owner in ALLOWED and source_owner!=owner
        api=authenticate(source_owner)
        for ref in sorted({r['source_ref'] for r in selected if r['source_ref'].startswith(source_owner+'/')}):
            urls={e.file_name:e.url for page in output_pages(api,ref) for e in page.files}
            for row in selected:
                if row['source_ref']!=ref:continue
                assert row['source_path'] in urls
                url=urls[row['source_path']]
                with requests.get(url,stream=True,timeout=(15,30)) as response:
                    assert response.status_code==200,'Header HTTP '+str(response.status_code)
                    size=int(response.headers['Content-Length'])
                assert 0<size<100_000_000
                sources.append(dict(**row,bytes=size,get=url))
    assert len(sources)==len(route['transfer_pins']) and len({r['path'] for r in sources})==len(sources)
    pins=[{k:v for k,v in r.items() if k!='get'} for r in sources]
    api=authenticate(owner);capabilities=[];tokens=[]
    for row in sources:
        request=ApiStartBlobUploadRequest();request.type=ApiBlobType.DATASET
        request.name=Path(row['path']).name;request.content_length=row['bytes']
        with api.build_kaggle_client() as client:target=client.blobs.blob_api_client.start_blob_upload(request)
        capabilities.append(dict(get=row['get'],put=target.create_url));tokens.append(target.token)
    body=json.dumps(dict(owner=owner,pins=pins,urls=capabilities),sort_keys=True).encode()
    digest=hashlib.sha256(body).hexdigest();slug='sc203-v25-w5-assets-r1-descriptor'
    private_body=private.parent/(label+'-descriptor')/'transport-descriptor.json'
    private_body.parent.mkdir(exist_ok=True,mode=0o700)
    fd=os.open(private_body,os.O_CREAT|os.O_TRUNC|os.O_WRONLY,0o600)
    with os.fdopen(fd,'wb') as stream:stream.write(body)
    state=dict(owner=owner,target_slug='sc203-v25-w5-assets-r1',tokens=tokens,pins=pins,routing_sha256=sha(route_path),
        descriptor_sha256=digest,descriptor_ref=owner+'/'+slug,state='DESCRIPTOR_CREATE_INTENT')
    write(private,state,private=True)
    request=ApiStartBlobUploadRequest();request.type=ApiBlobType.DATASET
    request.name='transport-descriptor.json';request.content_length=len(body)
    with api.build_kaggle_client() as client:target=client.blobs.blob_api_client.start_blob_upload(request)
    response=requests.put(target.create_url,data=body,headers={'Content-Length':str(len(body))},timeout=60)
    assert response.status_code in [200,201]
    item=ApiDatasetNewFile();item.token=target.token
    new_dataset(api,owner,slug,[item]);package_ready(state)


if __name__=='__main__':
    try:main()
    except Exception as error:
        import traceback
        print('W5_ASSETS_TRANSFER_FAILED',type(error).__name__,str(error) if isinstance(error,AssertionError) else '',
            'HTTP',getattr(getattr(error,'response',None),'status_code',None),
            [(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(error.__traceback__)],flush=True)
        raise SystemExit(1) from None
