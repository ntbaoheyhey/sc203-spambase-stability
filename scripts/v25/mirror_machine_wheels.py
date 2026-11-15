"""Stream the Kaggle-built ear dependencies to a private owner-local dataset."""
from datetime import datetime,timezone
import hashlib
import io
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import authenticate,output_pages
from mirror_stage_checkpoint import HashingReader


def main():
    import requests
    from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest,ApiBlobType
    from kagglesdk.datasets.types.dataset_api_service import ApiCreateDatasetRequest,ApiDatasetNewFile,ApiGetDatasetMetadataRequest
    path=Path('outputs/v25/provenance/machine_wheels_lquangnhtt.json');api=authenticate('lquangnhtt')
    if path.exists():record=json.loads(path.read_text())
    else:
        folder=Path('outputs/v25/jobs/machine-assets-r1');manifest=json.loads((folder/'manifest.json').read_text())
        result_path=folder/'collected/machine-assets/result.json';result=json.loads(result_path.read_text())
        digest=hashlib.sha256(result_path.read_bytes()).hexdigest()
        assert manifest['status']=='COMPLETE' and any(o['path']==str(result_path) and o['sha256']==digest for o in manifest['outputs'])
        entries={e.file_name:e for p in output_pages(api,manifest['kernel_ref']) for e in p.files}
        files=[]
        def upload(name,stream,size,expected):
            req=ApiStartBlobUploadRequest();req.type=ApiBlobType.DATASET;req.name=name;req.content_length=size
            with api.build_kaggle_client() as client:target=client.blobs.blob_api_client.start_blob_upload(req)
            reader=HashingReader(stream,size)
            response=requests.put(target.create_url,data=reader,headers={'Content-Length':str(size)},timeout=(30,180))
            assert response.status_code in [200,201] and reader.count==size and reader.digest.hexdigest()==expected
            file=ApiDatasetNewFile();file.token=target.token;files.append(file)
        with requests.get(entries['machine-assets/machine-wheels.bin'].url,stream=True,timeout=(30,120)) as response:
            assert response.status_code==200
            upload('machine-wheels.bin',response.raw,result['wheel_archive_bytes'],result['wheel_archive_sha256'])
        body=result_path.read_bytes();upload('result.json',io.BytesIO(body),len(body),digest)
        req=ApiCreateDatasetRequest();req.owner_slug='lquangnhtt';req.slug='sc203-v25-machine-wheels'
        req.title='SC203 v25 machine ear offline wheels';req.is_private=True;req.license_name='other';req.files=files
        req.description='Private owner-local wheel runtime built on Kaggle CPU, full SHA256 provenance, no sharing changes.'
        with api.build_kaggle_client() as client:created=client.datasets.dataset_api_client.create_dataset(req)
        record=dict(ref='lquangnhtt/'+req.slug,status=created.status,error=created.error,private_requested=True,
            source_ref=manifest['kernel_ref'],source_result_sha256=digest,archive_sha256=result['wheel_archive_sha256'],
            archive_bytes=result['wheel_archive_bytes'],observed_utc=datetime.now(timezone.utc).isoformat(),sharing_changes=False,mac_files=0)
        path.write_text(json.dumps(record,indent=2)+'\n');assert not created.error
    req=ApiGetDatasetMetadataRequest();req.owner_slug,req.dataset_slug=record['ref'].split('/')
    with api.build_kaggle_client() as client:metadata=client.datasets.dataset_api_client.get_dataset_metadata(req)
    assert not metadata.error_message and metadata.info.is_private
    record['private_verified']=True;path.write_text(json.dumps(record,indent=2)+'\n')
    print(record['ref'],'PRIVATE_VERIFIED',flush=True)


if __name__=='__main__':
    try:main()
    except Exception as error:
        print('MACHINE_WHEEL_RELAY_FAILED',type(error).__name__,flush=True)
        raise SystemExit(1)
