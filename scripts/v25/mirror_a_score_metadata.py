"""Copy verified small score metadata into one private owner-local dataset."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import ALLOWED,authenticate
from mirror_stage_checkpoint import HashingReader
from prepare_a_chunk_analysis import verified


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--account',choices=sorted(ALLOWED),required=True)
    p.add_argument('--label',required=True)
    p.add_argument('--score-job',action='append',required=True)
    p.add_argument('--kind',choices=['a','w3','w5'],default='a')
    args=p.parse_args()
    assert re.fullmatch('[a-z0-9-]{1,35}',args.label)
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert len(set(args.score_job))==len(args.score_job)
    receipt=Path('outputs/v25/provenance')/(args.kind+'_score_metadata_'+args.label+'.json')
    slug='sc203-v25-'+args.kind+'-score-meta-'+args.label
    api=authenticate(args.account)
    from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest,ApiBlobType
    from kagglesdk.datasets.types.dataset_api_service import ApiCreateDatasetRequest,ApiDatasetNewFile,ApiGetDatasetMetadataRequest
    import requests
    if receipt.exists():
        record=json.loads(receipt.read_text())
        assert record['owner']==args.account and record['jobs']==sorted(args.score_job)
        # A prior create may have succeeded even when the response was lost.
        # Read back the deterministic ref; never blindly create another dataset.
    else:
        local=[]; pins=[]
        for job in sorted(args.score_job):
            root=args.kind+'-score'
            result,m,data=verified(job,root+'/result.json')
            table_name='per_ear.jsonl' if args.kind=='w5' else 'per_item.jsonl'
            table,_,_=verified(job,root+'/'+table_name)
            assert data['per_ear_sha256' if args.kind=='w5' else 'per_item_sha256']==sha(table)
            if args.kind=='a':
                assert data['official_split']=='train' and not data['fresh_test_accessed']
            elif args.kind=='w3':
                assert data['status']=='COMPLETE_W3_PART' and data['repeats_identical'] and data['labels_produced']==0
            else:
                assert data['status']=='COMPLETE_W5_RAW_SCORES' and data['official_split']=='train'
                assert not data['reserve_accessed'] and not data['threshold_fitting'] and not data['method_selection']
            files=[]
            items=[('result.json',result),(table_name,table)]
            if args.kind=='w3':
                for suffix in ['per_5s.jsonl','local_1s.jsonl']:
                    path,_,_=verified(job,root+'/'+suffix)
                    items.append((suffix,path))
            for suffix,path in items:
                assert path.stat().st_size<5_000_000
                name=job+'--'+suffix
                files.append(dict(filename=name,sha256=sha(path),bytes=path.stat().st_size,source_path=str(path)))
                local.append((name,path))
            pins.append(dict(job=job,source_account=m['account'],source_ref=m['kernel_ref'],files=files))
        record=dict(owner=args.account,ref=args.account+'/'+slug,jobs=sorted(args.score_job),pins=pins,
                    private_requested=True,private_verified=False,sharing_changes=False,
                    audio_files=0,model_files=0,observed_utc=datetime.now(timezone.utc).isoformat())
        uploads=[]
        for name,path in local:
            req=ApiStartBlobUploadRequest();req.type=ApiBlobType.DATASET;req.name=name;req.content_length=path.stat().st_size
            with api.build_kaggle_client() as client:
                target=client.blobs.blob_api_client.start_blob_upload(req)
            with path.open('rb') as stream:
                reader=HashingReader(stream,path.stat().st_size)
                response=requests.put(target.create_url,data=reader,headers={'Content-Length':str(path.stat().st_size)},timeout=(30,180))
                assert response.status_code in [200,201]
                assert reader.count==path.stat().st_size and reader.digest.hexdigest()==sha(path)
            entry=ApiDatasetNewFile();entry.token=target.token;uploads.append(entry)
        record['state']='CREATE_INTENT'
        receipt.write_text(json.dumps(record,indent=2)+'\n')
        req=ApiCreateDatasetRequest();req.owner_slug=args.account;req.slug=slug
        req.title='SC203 '+args.kind.upper()+' score metadata '+args.label
        req.is_private=True;req.license_name='other';req.files=uploads
        req.description='Private verified score metadata only. Original source hashes retained; no audio, models or sharing changes.'
        with api.build_kaggle_client() as client:
            created=client.datasets.dataset_api_client.create_dataset(req)
        assert not created.error
        record['state']='CREATED'
        receipt.write_text(json.dumps(record,indent=2)+'\n')
    req=ApiGetDatasetMetadataRequest();req.owner_slug,req.dataset_slug=record['ref'].split('/')
    with api.build_kaggle_client() as client:
        metadata=client.datasets.dataset_api_client.get_dataset_metadata(req)
    assert not metadata.error_message and metadata.info.is_private
    record.update(private_verified=True,state='PRIVATE_VERIFIED')
    receipt.write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(dict(ref=record['ref'],jobs=len(record['jobs']),private_verified=True,audio_files=0)))


if __name__=='__main__':
    try:
        main()
    except Exception as error:
        print('A_SCORE_METADATA_TRANSPORT_FAILED',type(error).__name__,flush=True)
        raise SystemExit(1)
