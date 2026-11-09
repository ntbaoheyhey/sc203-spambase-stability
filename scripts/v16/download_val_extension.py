"""Download eight metadata-selected variants of existing official-val sources."""
from common import *
import io
import traceback
import urllib.request
import numpy as np
import soundfile as sf
from sonic_refine.data import viewer_row
from sonic_refine.common import DATA_REV

PLAN=OUT/'val-coverage-extension-plan-v4/plan.json'
DEST=OUT/'val-extension-download'
MEDIA=OUT/'local-only/val-extension-inputs'


def main():
    ctx=launch('val-extension-download',__file__,device='network-cpu',parameters=dict(
        plan=artifact(PLAN),expected_samples=8,official_split='val',new_gpu_hours=0,
        selected_by_metadata_only=True,automatic_retries=0,max_transfer_bytes=500000000))
    guard=mutex('val-extension-download');DEST.mkdir();MEDIA.mkdir()
    plan=read(PLAN);old=read(OUT/'official-execution-preflight-v2/val_manifest.json')['rows']
    sources={r['source_id']:r for r in old};rows=plan['added'];assert len(rows)==8
    done=[];used=0
    try:
        for row in rows:
            stop();assert row['official_split']=='val' and row['source_id'] in sources
            sid=row['id'];folder=MEDIA/sid;folder.mkdir()
            put(DEST/(sid+'-intent.json'),dict(utc=now(),row=row,revision=DATA_REV,attempts=1))
            data=viewer_row(row);files={}
            for col,branch in [('input_flac','input'),('gt_flac','clean')]:
                rawpath=folder/(branch+'.flac')
                with urllib.request.urlopen(data[col][0]['src'],timeout=60) as response,rawpath.open('xb') as stream:
                    while True:
                        block=response.read(131072)
                        if not block:break
                        used+=len(block)
                        if used>ctx['parameters']['max_transfer_bytes']:raise RuntimeError('Download budget exceeded')
                        stream.write(block)
                wave,sr=sf.read(rawpath,always_2d=True)
                assert sr==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
                wav=folder/(sid+'_'+branch+'.wav');sf.write(wav,wave,sr,subtype='PCM_16')
                if branch=='clean':
                    assert sha(wav)==sources[row['source_id']]['audio']['clean']['sha256'],'Existing clean-source hash mismatch'
                files[branch]=dict(artifact(wav),original_flac=artifact(rawpath),frames=len(wave),sr=sr)
            receipt=DEST/(sid+'-receipt.json')
            put(receipt,dict(utc=now(),sample_id=sid,source_id=row['source_id'],official_split='val',
                dataset_revision=DATA_REV,files=files,metadata=data['meta'],transfer_bytes_cumulative=used))
            done.append(artifact(receipt));print(json.dumps(dict(completed=len(done),expected=8,sample_id=sid)),flush=True)
        result=dict(status='COMPLETE',samples=8,sources=len({r['source_id'] for r in rows}),receipts=done)
    except BaseException as exc:
        result=dict(status='FAIL',error_type=type(exc).__name__,error=redact(str(exc)),
            traceback=redact(traceback.format_exc()),completed=len(done),receipts=done,automatic_retry=False)
    result.update(utc=now(),transfer_bytes=used,new_gpu_hours=0,metrics_computed=False)
    put(DEST/'result.json',result)
    record(ctx,'v16_val_extension_download',[DEST/'result.json',*[p['path'] for p in done]],
        status=result['status'],split='official_val',seed=20261108)
    print(json.dumps({k:v for k,v in result.items() if k not in ('receipts','traceback')}),flush=True)
    return 0 if result['status']=='COMPLETE' else 3


if __name__=='__main__':raise SystemExit(main())
