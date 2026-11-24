"""Stream the locked K1 proxy inputs to an allowed owner's private dataset."""
from datetime import datetime,timezone
import hashlib,io,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import authenticate,output_pages
from mirror_stage_checkpoint import HashingReader


def main():
    import requests
    from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest,ApiBlobType
    from kagglesdk.datasets.types.dataset_api_service import ApiCreateDatasetRequest,ApiDatasetNewFile,ApiGetDatasetMetadataRequest
    owner='aajayagh';receipt=Path('outputs/v25/provenance/k1_long_inputs_aajayagh.json')
    assert not receipt.exists(),'Inspect existing receipt before any repeat'
    folder=Path('outputs/v25/jobs/k1-long-stage-r2');m=json.loads((folder/'manifest.json').read_text())
    source=folder/'collected/k1-long-stage/result.json';digest=hashlib.sha256(source.read_bytes()).hexdigest()
    assert m['status']=='COMPLETE' and any(o['path']==str(source) and o['sha256']==digest for o in m['outputs'])
    staged=json.loads(source.read_text());assert staged['n_items']==12
    api=authenticate(m['account'])
    entries={e.file_name:e for p in output_pages(api,m['kernel_ref']) for e in p.files}
    api=authenticate(owner)  # Source signed URLs are already in memory; never logged.
    uploaded={};files=[];records=[]
    def upload(name,stream,size,expected):
        req=ApiStartBlobUploadRequest();req.type=ApiBlobType.DATASET;req.name=name;req.content_length=size
        with api.build_kaggle_client() as client:target=client.blobs.blob_api_client.start_blob_upload(req)
        reader=HashingReader(stream,size)
        response=requests.put(target.create_url,data=reader,headers={'Content-Length':str(size)},timeout=(30,180))
        assert response.status_code in [200,201] and reader.count==size and reader.digest.hexdigest()==expected
        f=ApiDatasetNewFile();f.token=target.token;files.append(f)
        records.append(dict(filename=name,bytes=size,sha256=expected))
    for row in staged['rows']:
        for role in ['C','X']:
            digest_audio=row[role+'_sha256'];name=digest_audio+'_'+role+'.wav'
            if name not in uploaded:
                entry=entries['k1-long-stage/'+row[role+'_file']]
                with requests.get(entry.url,stream=True,timeout=(30,120)) as response:
                    assert response.status_code==200
                    size=int(response.headers['Content-Length']);assert size<20_000_000
                    upload(name,response.raw,size,digest_audio)
                uploaded[name]=True
            row[role+'_file']=name
        print('K1_PROXY_RELAYED',row['id'],flush=True)
    staged.update(transport_only=True,parent_source_ref=m['kernel_ref'],parent_result_sha256=digest)
    body=(json.dumps(staged,indent=2)+'\n').encode();stage_hash=hashlib.sha256(body).hexdigest()
    upload('k1-long-stage-mirror.json',io.BytesIO(body),len(body),stage_hash)
    req=ApiCreateDatasetRequest();req.owner_slug=owner;req.slug='sc203-v25-k1-long-inputs'
    req.title='SC203 v25 K1 locked long proxy inputs';req.is_private=True;req.license_name='other';req.files=files
    req.description='Private hash-verified transport of locked SC203 K1 proxy inputs. No scientific computation or sharing changes.'
    with api.build_kaggle_client() as client:created=client.datasets.dataset_api_client.create_dataset(req)
    record=dict(owner=owner,ref=owner+'/'+req.slug,status=created.status,error=created.error,
        source_ref=m['kernel_ref'],source_result_sha256=digest,stage_result_sha256=stage_hash,
        stage_result_name='k1-long-stage-mirror.json',files=records,n_items=12,private_requested=True,
        observed_utc=datetime.now(timezone.utc).isoformat(),mac_audio_files=0,sharing_changes=False)
    receipt.write_text(json.dumps(record,indent=2)+'\n');assert not created.error
    request=ApiGetDatasetMetadataRequest();request.owner_slug,request.dataset_slug=record['ref'].split('/')
    with api.build_kaggle_client() as client:metadata=client.datasets.dataset_api_client.get_dataset_metadata(request)
    assert not metadata.error_message and metadata.info.is_private
    record['private_verified']=True;receipt.write_text(json.dumps(record,indent=2)+'\n')
    print(record['ref'],'PRIVATE_VERIFIED',len(uploaded),'unique audio files',flush=True)


if __name__=='__main__':
    try:main()
    except Exception as error:
        print('K1_PROXY_RELAY_FAILED',type(error).__name__,flush=True)
        raise SystemExit(1)
