"""Copy an existing hash-verified wheel archive into private owner-local datasets."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import ALLOWED,authenticate


def main():
    import requests
    from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest,ApiBlobType
    from kagglesdk.datasets.types.dataset_api_service import ApiCreateDatasetRequest,ApiDatasetNewFile,ApiGetDatasetMetadataRequest
    p=argparse.ArgumentParser();p.add_argument('account',choices=sorted(ALLOWED));args=p.parse_args()
    account=args.account;api=authenticate(account)
    path=Path('outputs/v25/provenance')/('wheels_'+account+'.json')
    if path.exists():record=json.loads(path.read_text())
    else:
        archive=Path('.qa/v25-wheel-mirror-source/offline-wheels.bin')
        digest=hashlib.sha256(archive.read_bytes()).hexdigest()
        assert archive.stat().st_size==25876480 and digest=='9d2fd976c0eb7c40f5117d591c295579a80a03c248237f1f917d6afd137ce352'
        req=ApiStartBlobUploadRequest();req.type=ApiBlobType.DATASET;req.name=archive.name;req.content_length=archive.stat().st_size
        with api.build_kaggle_client() as client:upload=client.blobs.blob_api_client.start_blob_upload(req)
        with archive.open('rb') as f:response=requests.put(upload.create_url,data=f,timeout=(30,180))
        assert response.status_code in [200,201]
        file=ApiDatasetNewFile();file.token=upload.token
        req=ApiCreateDatasetRequest();req.owner_slug=account;req.slug='sc203-v25-offline-wheels-20261115'
        req.title='SC203 v25 offline wheels 20261115';req.is_private=True;req.license_name='other';req.files=[file]
        req.description='Private owner-local copy of the pinned SC203 runtime wheel archive. No sharing changes.'
        with api.build_kaggle_client() as client:created=client.datasets.dataset_api_client.create_dataset(req)
        record=dict(owner=account,ref=account+'/'+req.slug,status=created.status,error=created.error,
            archive_sha256=digest,archive_bytes=archive.stat().st_size,created_utc=datetime.now(timezone.utc).isoformat(),private_requested=True,sharing_changes=False)
        path.write_text(json.dumps(record,indent=2)+'\n');assert not created.error
    req=ApiGetDatasetMetadataRequest();req.owner_slug,req.dataset_slug=record['ref'].split('/')
    assert req.owner_slug==account
    with api.build_kaggle_client() as client:metadata=client.datasets.dataset_api_client.get_dataset_metadata(req)
    assert not metadata.error_message and metadata.info.is_private
    record['private_verified']=True;path.write_text(json.dumps(record,indent=2)+'\n')
    print(record['ref'],'PRIVATE_VERIFIED',flush=True)


if __name__=='__main__':
    try:main()
    except Exception as error:
        print('WHEEL_MIRROR_FAILED',type(error).__name__,flush=True)
        raise SystemExit(1)
