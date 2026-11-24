"""One diagnosed DAC recovery, preserving every completed SAME-L render."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile
from pack_job import BASE, pack
from remote_v20c import Session
from common import now, put, artifact, sha, stop, redact


def read(path):
    return json.loads(path.read_text())


def prepare(shard):
    old=BASE/('codec-comparison-'+str(shard))
    assert read(old/'collection.json')['status']=='ERROR'
    data=read(old/'inputs.json');sources={r['source_id'] for r in data['rows']}
    root=old/'collected/codec-comparison'
    assert not (root/'result.json').exists()
    assert not list(root.glob('*/DAC-44k-result.json'))
    setup=read(root/'SAME-L-setup.json');assert setup['status']=='PASS'
    records={};paths=[root/'SAME-L-setup.json']
    for source in sorted(sources):
        folder=root/source;intent=read(folder/'SAME-L-intent.json');result=read(folder/'SAME-L-result.json')
        assert intent['pin']==setup['pin'] and sha(folder/'SAME-L.wav')==result['sha256']
        records[source]=dict(source_id=source,official_split='train',clean_sha256=intent['clean_sha256'],codecs={'SAME-L':result})
        paths += [folder/('SAME-L'+suffix) for suffix in ('.wav','-intent.json','-result.json')]
    assert len(records)==20
    dest=BASE.parent/'v20c'/('codec-preserved-'+str(shard));dest.mkdir(exist_ok=False)
    archive=dest/'same-preserved.bin'
    evidence=dict(sources=records,metric_calls=0,original=artifact(old/'collection.json'))
    with tarfile.open(archive,'w') as tar:
        for path in paths:tar.add(path,arcname=str(path.relative_to(root)))
        raw=json.dumps(evidence,sort_keys=True).encode();item=tarfile.TarInfo('preserved.json');item.size=len(raw)
        tar.addfile(item,io.BytesIO(raw))
    account=('aajayagh','lquangnhtt')[shard-1]
    put(dest/'prepared.json',dict(status='VERIFIED_LOCAL',sources=20,metric_calls=0,account=account,
        dataset=account+'/sc203-v20-same-preserved-'+str(shard)+'-20261110',archive=artifact(archive),bytes=archive.stat().st_size))
    print(dest)


def upload(shard):
    dest=BASE.parent/'v20c'/('codec-preserved-'+str(shard));spec=read(dest/'prepared.json')
    archive=Path(spec['archive']['path']);assert sha(archive)==spec['archive']['sha256']
    assert not (dest/'upload-intent.json').exists(), 'Reconcile only; never resend'
    session=None;result=dict(account=spec['account'],dataset=spec['dataset'])
    try:
        session=Session(spec['account'],dest/'transport',{'StartBlobUpload','CreateDataset'})
        from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest,ApiBlobType
        from kagglesdk.datasets.types.dataset_api_service import ApiCreateDatasetRequest,ApiDatasetNewFile,ApiGetDatasetRequest
        stop();put(dest/'upload-intent.json',dict(utc=now(),prepared=artifact(dest/'prepared.json'),single_call=True,private=True))
        req=ApiStartBlobUploadRequest();req.type=ApiBlobType.DATASET;req.name=archive.name
        req.content_length=archive.stat().st_size;req.last_modified_epoch_seconds=int(archive.stat().st_mtime)
        session.operation='preserve_completed_codec_outputs'
        with session.api.build_kaggle_client() as c:blob=c.blobs.blob_api_client.start_blob_upload(req)
        session.allow_storage(blob.create_url)
        with archive.open('rb') as f:
            with session.requests.Session() as http:
                response=http.put(blob.create_url,data=f,headers={'Content-Length':str(archive.stat().st_size)})
        assert response.status_code in (200,201)
        req=ApiCreateDatasetRequest();req.owner_slug,req.slug=spec['dataset'].split('/')
        req.title='SC203 v20 SAME preserved '+str(shard)+' 20261110';req.is_private=True
        req.license_name='other';req.category_ids=[];req.description='Private unchanged train codec outputs; original licenses apply.'
        item=ApiDatasetNewFile();item.token=blob.token;req.files=[item]
        stop();put(dest/'create-intent.json',dict(utc=now(),dataset=spec['dataset'],private=True,single_call=True))
        session.operation='create_private_preserved_codec_input'
        with session.api.build_kaggle_client() as c:created=c.datasets.dataset_api_client.create_dataset(req)
        assert not created.error
        put(dest/'created.json',dict(utc=now(),ref=created.ref,status=created.status))
        result.update(status='CREATED_PENDING_VERIFICATION',archive=spec['archive'])
    except BaseException as e:
        result.update(status='BLOCKED_RECONCILE_NO_RETRY',error_type=type(e).__name__,http_status=getattr(e,'status',None),message=redact(str(e)))
    finally:
        if session:session.close()
        put(dest/'upload-result.json',dict(result,utc=now()))
    print(json.dumps(result))


def verify(shard):
    dest=BASE.parent/'v20c'/('codec-preserved-'+str(shard));spec=read(dest/'prepared.json')
    assert read(dest/'created.json')['ref'].removeprefix('/datasets/')==spec['dataset']
    assert not (dest/'verified.json').exists()
    session=Session(spec['account'],dest/'verification',{'ListDatasets','ListDatasetFiles'},read_only_account_lock=True)
    try:
        session.operation='verify_existing_private_owner_inventory';matches=[]
        for page in range(1,101):
            rows=session.api.dataset_list(mine=True,page=page)
            matches.extend(row for row in rows if row.ref.removeprefix('/datasets/')==spec['dataset'])
            if not rows:break
        else:raise RuntimeError('Incomplete owner inventory')
        assert len(matches)==1 and matches[0].is_private
        listing=session.api.dataset_list_files(spec['dataset'],page_size=100)
        files=[dict(name=f.name,bytes=f.total_bytes) for f in listing.dataset_files]
        assert not listing.next_page_token and files==[dict(name='same-preserved.bin',bytes=spec['bytes'])]
        put(dest/'verified.json',dict(status='VERIFIED_PRIVATE',utc=now(),dataset=spec['dataset'],private=True,
            version=matches[0].current_version_number,files=files,archive=spec['archive'],
            remote_hash_check='required in recovery worker before any render',new_create_calls=0))
        print(json.dumps(read(dest/'verified.json')))
    finally:session.close()


def package(shard, tag='hopfix'):
    dest=BASE.parent/'v20c'/('codec-preserved-'+str(shard));prepared=read(dest/'prepared.json')
    assert read(dest/'verified.json')['status']=='VERIFIED_PRIVATE'
    old=BASE/('codec-comparison-'+str(shard));spec=read(old/'inputs.json');meta=read(old/'spec.json')
    files={name:'scripts/v20/'+name for name in ('kaggle_runtime.py','codec_comparison.py','generation_worker.py')}
    # SAME-L is complete; its code stays pinned for source verification, never loaded again.
    source_root=Path('.qa/v20c-stable-audio-3')
    for path in (source_root/'stable_audio_3').rglob('*.py'):files[str(path.relative_to(source_root))]=str(path)
    spec['source_hashes']={name:sha(path) for name,path in files.items()}
    spec['recovery']=dict(archive_name='same-preserved.bin',archive_sha256=prepared['archive']['sha256'],
        prior=artifact(old/'collection.json'),diagnosis=artifact(BASE.parent/'v20c/dac-shape-diagnosis.json'))
    if tag=='tempfix':
        failed=BASE/('codec-comparison-'+str(shard)+'-hopfix')
        assert read(failed/'latest-status.json')['status']=='ERROR'
        spec['recovery']['setup_failure']=artifact(failed/'collected/kernel.redacted.log')
    print(pack('codec-comparison-'+str(shard)+'-'+tag,meta['account'],files,
        'from kaggle_runtime import configure\nconfigure()\nfrom codec_comparison import main\nmain(bundle["spec"])',
        spec,gpu=True,timeout=7200,datasets=[prepared['dataset']],kernels=meta['kernels']))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=('prepare','upload','verify','package'));p.add_argument('shard',type=int,choices=(1,2))
    p.add_argument('--tag',choices=('hopfix','tempfix'),default='hopfix')
    args=p.parse_args()
    if args.action=='package':package(args.shard,args.tag)
    else:{'prepare':prepare,'upload':upload,'verify':verify}[args.action](args.shard)
