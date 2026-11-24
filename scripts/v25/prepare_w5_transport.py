"""Transport ten sealed mentor cleans; the Mac handles only metadata/capabilities."""
import argparse,hashlib,json,os,sys
from datetime import datetime,timezone
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import authenticate,output_pages
from prepare_mentor_transport import write,metadata,new_dataset,package
from prepare_ear_pair import sha,verified
from prepare_t0 import unpack


def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['prepare','finalize'])
    args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    owner='cementtttt';label='mentor-w5-clean-'+owner+'-r1';job='transport-'+label
    folder=Path('outputs/v25/jobs')/job
    private=Path('.qa/v25j/private')/(label+'.json')
    receipt=Path('outputs/v25/provenance')/(label+'.json')
    from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest,ApiBlobType
    from kagglesdk.datasets.types.dataset_api_service import ApiDatasetNewFile,ApiUploadDirectoryInfo
    if args.action=='finalize':
        proof,manifest,result=verified(job,'mentor-transport/result.json')
        state=json.loads(private.read_text());spec=unpack(folder/'run.py')['spec']
        assert result['n_files']==len(spec['pins'])==10
        assert result['descriptor_sha256']==spec['descriptor_sha256']
        assert result['files']==[dict(**p,uploaded=True) for p in spec['pins']]
        api=authenticate(owner);ref=owner+'/'+state['target_slug']
        if not receipt.exists():
            tree={'files':[],'directories':{}}
            for pin,token in zip(spec['pins'],state['tokens'],strict=True):
                node=tree
                for part in Path(pin['path']).parts[:-1]:node=node['directories'].setdefault(part,{'files':[],'directories':{}})
                item=ApiDatasetNewFile();item.token=token;node['files'].append(item)
            def directories(node):
                values=[]
                for name,child in node['directories'].items():
                    item=ApiUploadDirectoryInfo();item.name=name;item.files=child['files'];item.directories=directories(child);values.append(item)
                return values
            record=dict(ref=ref,owner=owner,kind='w5clean',state='CREATE_INTENT',private_verified=False,
                transport_job=job,transport_result_sha256=sha(proof),pins=spec['pins'],
                observed_utc=datetime.now(timezone.utc).isoformat(),sharing_changes=False,mac_audio_bytes=0,mac_model_bytes=0)
            write(receipt,record)
            new_dataset(api,owner,state['target_slug'],tree['files'],directories(tree))
        record=json.loads(receipt.read_text());metadata(api,ref)
        record.update(private_verified=True,state='PRIVATE_VERIFIED');write(receipt,record)
        print(json.dumps(dict(ref=ref,state='PRIVATE_VERIFIED',n_files=10)),flush=True)
        return
    assert not folder.exists() and not private.exists(),'Inspect existing intent; never duplicate transport'
    original=Path('outputs/v25/jobs/w5-domains-phase-r-sirvesta128-r1')
    failed=json.loads((original/'manifest.json').read_text())
    assert failed['status']=='ERROR' and failed['failure_class']=='platform_dns_before_worker_science'
    original_spec=unpack(original/'run.py')['spec'];assert len(original_spec['sources'])==10
    assets=Path('outputs/v25/provenance/w5_asset_bindings_v2.json')
    bindings=json.loads(assets.read_text())['cohorts']['phase_r']
    cleans={}
    for _,row in sorted(bindings.items()):
        if row['arms']['C']['kernel_ref'].startswith('sirvesta128/'):
            cleans.setdefault(row['source_id'],row['arms']['C'])
    assert set(cleans)==set(failed['source_ids'])
    api=authenticate('sirvesta128');urls={}
    for ref in sorted({r['kernel_ref'] for r in cleans.values()}):
        urls.update({(ref,e.file_name):e.url for page in output_pages(api,ref) for e in page.files})
    import requests
    sources=[]
    for row in original_spec['sources']:
        clean=cleans[row['source_id']]
        assert clean['sha256']==row['sha256'] and clean['path']==row['path_suffix']
        url=urls[(clean['kernel_ref'],clean['path'])]
        with requests.get(url,stream=True,timeout=(15,30)) as response:
            assert response.status_code==200 and int(response.headers['Content-Length'])==row['bytes']
        sources.append(dict(source_ref=clean['kernel_ref'],path=clean['path'],sha256=clean['sha256'],bytes=row['bytes'],get=url))
    pins=[{k:v for k,v in r.items() if k!='get'} for r in sources]
    api=authenticate(owner);capabilities=[];tokens=[]
    for row in sources:
        request=ApiStartBlobUploadRequest();request.type=ApiBlobType.DATASET;request.name=Path(row['path']).name;request.content_length=row['bytes']
        with api.build_kaggle_client() as client:target=client.blobs.blob_api_client.start_blob_upload(request)
        capabilities.append(dict(get=row['get'],put=target.create_url));tokens.append(target.token)
    body=json.dumps(dict(owner=owner,pins=pins,urls=capabilities),sort_keys=True).encode()
    digest=hashlib.sha256(body).hexdigest();slug='sc203-v25-'+label+'-descriptor'
    private_body=private.parent/(label+'-descriptor')/'transport-descriptor.json'
    private_body.parent.mkdir(exist_ok=True,mode=0o700)
    fd=os.open(private_body,os.O_CREAT|os.O_TRUNC|os.O_WRONLY,0o600)
    with os.fdopen(fd,'wb') as stream:stream.write(body)
    write(private,dict(owner=owner,target_slug='sc203-v25-w5-clean-sirvesta-r1',tokens=tokens,
        descriptor_sha256=digest,descriptor_ref=owner+'/'+slug,state='DESCRIPTOR_CREATE_INTENT'),private=True)
    request=ApiStartBlobUploadRequest();request.type=ApiBlobType.DATASET;request.name='transport-descriptor.json';request.content_length=len(body)
    with api.build_kaggle_client() as client:target=client.blobs.blob_api_client.start_blob_upload(request)
    response=requests.put(target.create_url,data=body,headers={'Content-Length':str(len(body))},timeout=60)
    assert response.status_code in [200,201]
    item=ApiDatasetNewFile();item.token=target.token
    new_dataset(api,owner,slug,[item]);metadata(api,owner+'/'+slug)
    package(owner,job,folder,pins,digest,owner+'/'+slug,assets)


if __name__=='__main__':
    try:main()
    except Exception as error:
        import traceback
        print('W5_TRANSPORT_FAILED',type(error).__name__,str(error) if isinstance(error,AssertionError) else '',
            [(Path(f.filename).name,f.lineno) for f in traceback.extract_tb(error.__traceback__)],flush=True)
        raise SystemExit(1) from None
