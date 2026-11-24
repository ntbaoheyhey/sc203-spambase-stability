"""Stream a verified failed-stage checkpoint into its owner's private dataset.

No audio is stored on the Mac. URLs and upload tokens exist in memory only.
This is transport and SHA256 bookkeeping; numerical checks run on Kaggle.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import ALLOWED, authenticate, output_pages


class HashingReader:
    def __init__(self, stream, length):
        self.stream = stream; self.length = length; self.count = 0
        self.digest = hashlib.sha256()

    def __len__(self): return self.length

    def read(self, n=-1):
        block = self.stream.read(min(n if n > 0 else 1048576, 1048576))
        self.count += len(block); self.digest.update(block)
        assert self.count <= self.length
        return block


def main():
    p=argparse.ArgumentParser(); p.add_argument('account', choices=sorted(ALLOWED)); a=p.parse_args()
    account=a.account; job='a-stage-'+account+'-r3'; folder=Path('outputs/v25/jobs')/job
    assert not Path('outputs/v25/provenance',f'a_checkpoint_{account}.json').exists(), 'Inspect existing checkpoint receipt; do not duplicate'
    checkpoint=folder/'collected/a-stage/per_item.jsonl'
    if not checkpoint.exists():
        print(account, 'NO_VERIFIED_CHECKPOINT'); return
    rows=[json.loads(line) for line in checkpoint.read_text().splitlines() if line]
    if not rows:
        print(account, 'NO_VERIFIED_CHECKPOINT'); return
    manifest=json.loads((folder/'manifest.json').read_text())
    assert manifest['account']==account and manifest['status']=='ERROR'
    digest=hashlib.sha256(checkpoint.read_bytes()).hexdigest()
    assert any(r['path']==str(checkpoint) and r['sha256']==digest for r in manifest['outputs'])
    api=authenticate(account)
    from kagglesdk.blobs.types.blob_api_service import ApiStartBlobUploadRequest, ApiBlobType
    from kagglesdk.datasets.types.dataset_api_service import ApiCreateDatasetRequest, ApiDatasetNewFile
    import requests
    outputs={entry.file_name:entry for page in output_pages(api,manifest['kernel_ref']) for entry in page.files}
    files=[]; receipts=[]
    def upload(name,stream,size,expected):
        req=ApiStartBlobUploadRequest();req.type=ApiBlobType.DATASET;req.name=name;req.content_length=size
        with api.build_kaggle_client() as client: target=client.blobs.blob_api_client.start_blob_upload(req)
        reader=HashingReader(stream,size)
        response=requests.put(target.create_url, data=reader, headers={'Content-Length':str(size)},timeout=(30,180))
        assert response.status_code in [200,201], 'Upload failed, HTTP '+str(response.status_code)
        assert reader.count==size and reader.digest.hexdigest()==expected, 'Checkpoint transport hash mismatch'
        new=ApiDatasetNewFile();new.token=target.token;files.append(new)
        receipts.append(dict(filename=name,bytes=size,sha256=expected))
    for item in rows:
        for role in ['C','X']:
            path='a-stage/'+item[role+'_file'];assert path in outputs
            with requests.get(outputs[path].url,stream=True,timeout=(30,120)) as response:
                assert response.status_code==200, 'Source output unavailable'
                size=int(response.headers['Content-Length'])
                assert size<20_000_000
                upload(item['id']+'_'+role+'.wav',response.raw,size,item[role+'_sha256'])
        print('CHECKPOINT_RELAYED',account,item['id'],flush=True)
    body=json.dumps(dict(source_ref=manifest['kernel_ref'],source_checkpoint_sha256=digest,
        rows=rows,files=receipts),indent=2).encode()
    upload('checkpoint.json',io.BytesIO(body),len(body),hashlib.sha256(body).hexdigest())
    req=ApiCreateDatasetRequest();req.owner_slug=account;req.slug='sc203-v25-a-checkpoint-r3'
    req.title='SC203 v25 verified A checkpoint r3';req.is_private=True;req.license_name='other';req.files=files
    req.description='Private owner-local SC203 transport checkpoint. No sharing changes. Original output hashes retained.'
    with api.build_kaggle_client() as client: result=client.datasets.dataset_api_client.create_dataset(req)
    record=dict(owner=account,ref=account+'/'+req.slug,status=result.status,error=result.error,
        n_items=len(rows),files=receipts,source_checkpoint_sha256=digest,
        observed_utc=datetime.now(timezone.utc).isoformat(),private_requested=True,sharing_changes=False,
        mac_audio_files=0,transport='stream source output to private Kaggle upload; bounded RAM; no audio decoding')
    Path('outputs/v25/provenance',f'a_checkpoint_{account}.json').write_text(json.dumps(record,indent=2)+'\n')
    assert not result.error
    print(json.dumps({k:v for k,v in record.items() if k!='files'}),flush=True)


if __name__=='__main__':
    try: main()
    except Exception as error:
        # Do not emit signed output/upload URLs from HTTP exception strings.
        print('CHECKPOINT_RELAY_FAILED',type(error).__name__,flush=True)
        raise SystemExit(1)
