"""Read only locked DEV_GATE inputs from the official revision; no scoring."""
from collections import defaultdict
from hashlib import sha256
import io
import json
from pathlib import Path
import shutil


def main(spec,out):
    import numpy as np
    import pyarrow.parquet as pq
    import soundfile as sf
    from huggingface_hub import HfFileSystem

    items=spec['items']
    assert all(r['split']=='DEV_GATE' and r['inner_split']=='train' for r in items)
    assert len({r['row_id'] for r in items})==len(items)
    out.mkdir(exist_ok=True)
    result=dict(status='PARTIAL',split='DEV_GATE',split_lock=spec['split_lock'],focus_pin=spec['focus_pin'],
                requested=len(items),items=[],failures=[],model_calls=0,metric_calls=0)
    def checkpoint():
        path=out/'result.json'
        tmp=path.with_suffix('.tmp')
        tmp.write_text(json.dumps(result,allow_nan=False))
        tmp.replace(path)
    checkpoint()
    source=HfFileSystem(token=False)
    by_shard=defaultdict(list)
    for r in items:by_shard[r['metadata_shard']].append(r)
    for shard, rows in by_shard.items():
        path=f"datasets/{spec['dataset']}@{spec['revision']}/data/{Path(shard).stem}.parquet"
        try:
            with source.open(path,'rb') as stream:
                pf=pq.ParquetFile(stream)
                remaining={r['row_ordinal_zero_based']:r for r in rows}
                assert len(remaining)==len(rows) and max(remaining)<pf.metadata.num_rows
                offset=0
                for group in range(pf.num_row_groups):
                    size=pf.metadata.row_group(group).num_rows
                    wanted=[(j,r) for j,r in remaining.items() if offset<=j<offset+size]
                    if wanted:
                        id_table=pf.read_row_group(group,columns=['id','meta'],use_threads=False)
                        assert all(id_table['id'][j-offset].as_py()==r['row_id'] for j,r in wanted)
                        for j,r in wanted:
                            raw=json.loads(id_table['meta'][j-offset].as_py())
                            assert raw['split']=='train' and str(raw['source_id'])==r['source_id']
                            for field in ('prompt','clip_start','clip_end','hidden_clipping','degradation_tracking'):
                                assert raw.get(field)==r.get(field),field
                        audio=pf.read_row_group(group,columns=['input_flac','gt_flac'],use_threads=False)
                        for j,r in wanted:
                            if shutil.disk_usage(out).free < 2_000_000_000:
                                result['stop']='Remote disk';checkpoint();return
                            folder=out/'items'/r['row_id'];folder.mkdir(parents=True,exist_ok=True)
                            record=dict(r,split_lock_sha256=spec['split_lock'],sample_rate=44100,channels=2,
                                        frames=1323000,score_support=[0,1320960],files=[])
                            for role,field in [('X','input_flac'),('C','gt_flac')]:
                                val=audio[field][j-offset].as_py()
                                blob=val['bytes'] if isinstance(val,dict) else val
                                assert isinstance(blob,bytes) and blob.startswith(b'fLaC')
                                wave,rate=sf.read(io.BytesIO(blob),dtype='float32',always_2d=True)
                                assert rate==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
                                digest=sha256(blob).hexdigest()
                                record[f'{role}_flac_sha256']=digest
                                record[f'{role}_pcm_float32_sha256']=sha256(wave.astype('<f4').tobytes()).hexdigest()
                                name=role+'.flac';(folder/name).write_bytes(blob)
                                record['files'].append(dict(name=name,bytes=len(blob),sha256=digest))
                            text=json.dumps(record,allow_nan=False)
                            (folder/'record.json').write_text(text)
                            result['items'].append(dict(row_id=r['row_id'],source_id=r['source_id'],
                                                       record_sha256=sha256(text.encode()).hexdigest()))
                            remaining.pop(j)
                        del audio
                    offset+=size
                assert not remaining
            checkpoint()
            print('DEV_GATE staged',len(result['items']),'of',len(items),flush=True)
        except Exception as exc:
            response=getattr(exc,'response',None)
            result['failures'].append(dict(shard=shard,exception=type(exc).__name__,
                http_status=getattr(response,'status_code',None),detail=str(exc).split('http')[0][:160]))
            checkpoint()
            # Keep fetched sources and respect upstream throttling.
            break
    if len(result['items'])==len(items):
        assert {r['row_id'] for r in result['items']}=={r['row_id'] for r in items}
        result['status']='COMPLETE'
    checkpoint()
