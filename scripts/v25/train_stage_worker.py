"""Revision-checked selected C audio on Kaggle; no model or metric execution."""
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import urlencode,urlparse
import urllib.request


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    import soundfile as sf
    started=time.perf_counter();out=Path('train-stage');out.mkdir();rows=[];used=0
    dataset='amaai-lab/SonicMasterDataset';revision=spec['dataset_revision']
    for item in spec['items']:
        assert item['official_split']=='train'
        query=urlencode(dict(dataset=dataset,config='default',split='train',
                             offset=item['global_index'],length=1))
        with urllib.request.urlopen('https://datasets-server.huggingface.co/rows?'+query,timeout=60) as response:
            data=json.load(response)
        wrapped=data['rows'][0];raw=wrapped['row'];meta=raw['meta']
        meta=json.loads(meta) if isinstance(meta,str) else meta
        assert wrapped['row_idx']==item['global_index'] and str(raw['id'])==item['id']
        assert str(meta['source_id'])==item['source_id'] and meta['split']=='train'
        assert meta['prompt']==item['prompt'] and meta['clip_start']==item['clip_start'] and meta['clip_end']==item['clip_end']
        url=raw['gt_flac'][0]['src'];parts=urlparse(url)
        prefix=f'/cached-assets/{dataset}/--/{revision}/--/default/train/{item["global_index"]}/gt_flac/'
        assert parts.scheme=='https' and parts.netloc=='datasets-server.huggingface.co' and parts.path.startswith(prefix), 'Unpinned cached audio; no fallback'
        folder=out/item['id'];folder.mkdir();flac=folder/'C.flac'
        with urllib.request.urlopen(url,timeout=120) as response,flac.open('wb') as stream:
            for block in iter(lambda:response.read(131072),b''):
                used+=len(block)
                assert used<=spec['max_transfer_bytes'],'Byte budget exhausted'
                stream.write(block)
        info=sf.info(flac);assert (info.frames,info.samplerate,info.channels)==(1323000,44100,2)
        wave,rate=sf.read(flac,dtype='float32',always_2d=True)
        assert np.isfinite(wave).all();wav=folder/'C.wav';sf.write(wav,wave,rate,subtype='FLOAT')
        row=dict(item,revision=revision,C_file=str(wav.relative_to(out)),C_sha256=sha(wav),
                 C_bytes=wav.stat().st_size,flac_sha256=sha(flac),flac_bytes=flac.stat().st_size,
                 frames=info.frames,sample_rate=info.samplerate,channels=info.channels,
                 original_subtype=info.subtype,export_subtype='FLOAT')
        rows.append(row)
        with (out/'per_item.jsonl').open('a') as stream:stream.write(json.dumps(row)+'\n')
        print('STAGED_C',item['id'],len(rows),flush=True)
    result=dict(status='COMPLETE_VERIFIED_TRAIN_C',rows=rows,n_sources=len(rows),
        pool_sha256=spec['pool_sha256'],dataset_revision=revision,transfer_bytes=used,
        wall_s=time.perf_counter()-started,gpu_h=0,metric_calls=0,model_calls=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='rows'}),flush=True)
