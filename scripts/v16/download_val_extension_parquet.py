"""Pinned-parquet fallback after the HF viewer returned 502; no HTTP retries."""
from common import *
import importlib.util
import traceback
import numpy as np
import soundfile as sf
import pyarrow.parquet as pq
from sonic_refine.common import DATA_REV, DATASET

PLAN=OUT/'val-coverage-extension-plan-v4/plan.json'
DEST=OUT/'val-extension-parquet'
MEDIA=OUT/'local-only/val-extension-parquet'


def main():
    ctx=launch('val-extension-parquet',__file__,device='network-cpu',parameters=dict(
        plan=artifact(PLAN),expected_samples=8,official_split='val',new_gpu_hours=0,
        automatic_retries=0,transport='revision-pinned parquet byte ranges',max_transfer_bytes=16000000000))
    guard=mutex('val-extension-download');DEST.mkdir();MEDIA.mkdir()
    previous=read(OUT/'val-extension-download/result.json')
    assert previous['status']=='FAIL' and previous['error']=='HTTP Error 502: Bad Gateway'
    spec=importlib.util.spec_from_file_location('v15_range_reader',Path('scripts/v15/listening_download_parquet_repair1.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    plan=read(PLAN);old=read(OUT/'official-execution-preflight-v2/val_manifest.json')['rows']
    sources={r['source_id']:r for r in old};rows=plan['added'];assert len(rows)==8
    log=[];budget={'used':0};done=[]
    try:
        for row in rows:
            stop();assert row['official_split']=='val' and row['source_id'] in sources
            sid=row['id'];folder=MEDIA/sid;folder.mkdir()
            put(DEST/(sid+'-intent.json'),dict(utc=now(),row=row,revision=DATA_REV,automatic_retries=0))
            url=f'https://huggingface.co/datasets/{DATASET}/resolve/{DATA_REV}/{row["shard"]}'
            files={}
            with module.RemoteFile(url,log,budget) as remote:
                parquet=pq.ParquetFile(remote,pre_buffer=False);start=0;group=None
                for i in range(parquet.num_row_groups):
                    count=parquet.metadata.row_group(i).num_rows
                    if start<=row['ordinal']<start+count:group=i;break
                    start+=count
                assert group is not None
                data=parquet.read_row_group(group,columns=['id','meta'],use_threads=False).slice(row['ordinal']-start,1).to_pylist()[0]
                meta=json.loads(data['meta']) if isinstance(data['meta'],str) else data['meta']
                assert data['id']==sid and str(meta['source_id'])==row['source_id'] and meta['split']=='val'
                assert meta['prompt']==row['prompt'] and meta['degradations_specifics']==row['specifics']
                for col,branch in [('input_flac','input'),('gt_flac','clean')]:
                    cell=parquet.read_row_group(group,columns=[col],use_threads=False).slice(row['ordinal']-start,1).to_pylist()[0][col]
                    payload=cell['bytes'] if isinstance(cell,dict) else cell
                    rawpath=folder/(branch+'.flac')
                    with rawpath.open('xb') as stream:stream.write(payload)
                    wave,sr=sf.read(rawpath,always_2d=True)
                    assert sr==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
                    wav=folder/(sid+'_'+branch+'.wav');sf.write(wav,wave,sr,subtype='PCM_16')
                    if branch=='clean':
                        assert sha(wav)==sources[row['source_id']]['audio']['clean']['sha256'],'Existing clean-source hash mismatch'
                    files[branch]=dict(artifact(wav),original_flac=artifact(rawpath),frames=len(wave),sr=sr)
                    del cell,payload,wave
            receipt=DEST/(sid+'-receipt.json')
            put(receipt,dict(utc=now(),sample_id=sid,source_id=row['source_id'],official_split='val',
                dataset_revision=DATA_REV,files=files,metadata=meta,transfer_bytes_cumulative=budget['used']))
            done.append(artifact(receipt));print(json.dumps(dict(completed=len(done),expected=8,sample_id=sid)),flush=True)
        result=dict(status='COMPLETE',samples=8,sources=len({r['source_id'] for r in rows}),receipts=done)
    except BaseException as exc:
        result=dict(status='FAIL',error_type=type(exc).__name__,error=redact(str(exc)),
            traceback=redact(traceback.format_exc()),completed=len(done),receipts=done,automatic_retry=False)
    result.update(utc=now(),transfer_bytes=budget['used'],new_gpu_hours=0,metrics_computed=False)
    put(DEST/'transport.json',log);put(DEST/'result.json',result)
    record(ctx,'v16_val_extension_parquet',[DEST/'result.json',DEST/'transport.json',*[p['path'] for p in done]],
        status=result['status'],split='official_val',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k not in ('receipts','traceback')}),flush=True)
    return 0 if result['status']=='COMPLETE' else 3


if __name__=='__main__':raise SystemExit(main())
