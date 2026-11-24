"""Relay the verified small Kaggle wheel archive into its owner's private dataset."""
import hashlib
import argparse
import io
import json
from pathlib import Path
import sys
from datetime import datetime, timezone
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import authenticate, output_pages


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--account',choices=['lquangnhtt','aajayagh'],default='lquangnhtt')
    args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    import requests
    from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest, ApiBlobType
    from kagglesdk.datasets.types.dataset_api_service import ApiCreateDatasetRequest, ApiDatasetNewFile, ApiGetDatasetMetadataRequest
    folder=Path('outputs/v25/jobs/analysis-wheels-r1')
    manifest=json.loads((folder/'manifest.json').read_text())
    path=folder/'collected/analysis-wheels/result.json'
    result=json.loads(path.read_text()); digest=hashlib.sha256(path.read_bytes()).hexdigest()
    assert manifest['status']=='COMPLETE' and manifest['account']=='lquangnhtt'
    assert any(o['path']==str(path) and o['sha256']==digest for o in manifest['outputs'])
    receipt=Path('outputs/v25/provenance')/('analysis_wheels_'+args.account+'.json')
    if receipt.exists():
        record=json.loads(receipt.read_text())
        assert record['ref']==args.account+'/sc203-v25-analysis-wheels'
        assert record['archive_sha256']==result['archive_sha256'] and not record['sharing_changes']
        api=authenticate(args.account)
        get=ApiGetDatasetMetadataRequest();get.owner_slug,get.dataset_slug=record['ref'].split('/')
        with api.build_kaggle_client() as client:checked=client.datasets.dataset_api_client.get_dataset_metadata(get)
        assert not checked.error_message and checked.info.is_private
        record['private_verified']=True;receipt.write_text(json.dumps(record,indent=2)+'\n')
        print(record['ref'],'PRIVATE_VERIFIED; no duplicate create',flush=True)
        return
    source_api=authenticate(manifest['account'])
    entries={e.file_name:e for p in output_pages(source_api,manifest['kernel_ref']) for e in p.files}
    response=requests.get(entries['analysis-wheels/analysis-wheels.bin'].url,timeout=120)
    assert response.status_code==200 and len(response.content)==result['archive_bytes']<5_000_000
    assert hashlib.sha256(response.content).hexdigest()==result['archive_sha256']
    # authenticate changes process-scoped credentials; finish the source read first.
    api=authenticate(args.account)
    files=[]
    for name,body in [('analysis-wheels.bin',response.content),('result.json',path.read_bytes())]:
        req=ApiStartBlobUploadRequest();req.type=ApiBlobType.DATASET;req.name=name;req.content_length=len(body)
        with api.build_kaggle_client() as client: upload=client.blobs.blob_api_client.start_blob_upload(req)
        sent=requests.put(upload.create_url,data=io.BytesIO(body),headers={'Content-Length':str(len(body))},timeout=120)
        assert sent.status_code in [200,201]
        file=ApiDatasetNewFile();file.token=upload.token;files.append(file)
    req=ApiCreateDatasetRequest();req.owner_slug=args.account;req.slug='sc203-v25-analysis-wheels'
    req.title='SC203 v25 offline analysis wheels';req.is_private=True;req.license_name='other';req.files=files
    req.description='Pinned Demucs inference dependencies built on Kaggle; source and wheel SHA256 recorded. Private owner-local runtime.'
    with api.build_kaggle_client() as client: created=client.datasets.dataset_api_client.create_dataset(req)
    record=dict(ref=req.owner_slug+'/'+req.slug,status=created.status,error=created.error,
        private_requested=True,source_ref=manifest['kernel_ref'],source_result_sha256=digest,
        archive_sha256=result['archive_sha256'],archive_bytes=result['archive_bytes'],
        observed_utc=datetime.now(timezone.utc).isoformat(),sharing_changes=False,mac_files=0)
    receipt.write_text(json.dumps(record,indent=2)+'\n')
    assert not created.error
    get=ApiGetDatasetMetadataRequest();get.owner_slug,get.dataset_slug=record['ref'].split('/')
    with api.build_kaggle_client() as client:checked=client.datasets.dataset_api_client.get_dataset_metadata(get)
    assert not checked.error_message and checked.info.is_private
    record['private_verified']=True;receipt.write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record),flush=True)


if __name__=='__main__':
    try: main()
    except Exception as error:
        print('WHEEL_RELAY_FAILED',type(error).__name__,flush=True)
        raise SystemExit(1)
