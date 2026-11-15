"""Owner-local copies of locked Phase A inputs and pinned runtime on Kaggle."""
import json
from pathlib import Path
import time
from urllib.parse import urlencode,urlparse
import urllib.request


def main(spec):
    assert Path('/kaggle/input').exists()
    import soundfile as sf
    import numpy as np
    from k0_regeneration_worker import stage,sha
    from train_stage_worker import retrieve
    start=time.perf_counter()
    stage(dict(spec['runtime'],items=[],provenance={},cohort_sha256=spec['cohort_sha256']))
    out=Path('a-stage');out.mkdir();rows=[];transferred=0
    dataset='amaai-lab/SonicMasterDataset';revision=spec['revision']
    for item in spec['rows']:
        query=urlencode(dict(dataset=dataset,config='default',split='train',offset=item['global_index'],length=1))
        def metadata(_attempt):
            with urllib.request.urlopen('https://datasets-server.huggingface.co/rows?'+query,timeout=60) as response:
                return json.load(response)
        wrapped=retrieve(metadata,out,item['id'],'metadata')['rows'][0]
        raw=wrapped['row'];meta=raw['meta'];meta=json.loads(meta) if isinstance(meta,str) else meta
        assert wrapped['row_idx']==item['global_index'] and str(raw['id'])==item['id']
        assert str(meta['source_id'])==item['source_id'] and meta['split']=='train'
        assert all(meta[k]==item[k] for k in ['prompt','alt_prompt','clip_start','clip_end'])
        folder=out/'audio'/item['id'];folder.mkdir(parents=True)
        for role,key in [('C','gt_flac'),('X','input_flac')]:
            url=raw[key][0]['src'];parts=urlparse(url)
            prefix=f'/cached-assets/{dataset}/--/{revision}/--/default/train/{item["global_index"]}/{key}/'
            assert parts.scheme=='https' and parts.netloc=='datasets-server.huggingface.co' and parts.path.startswith(prefix)
            def download(attempt):
                nonlocal transferred
                dest=folder/f'{role}-{attempt}.flac'
                with urllib.request.urlopen(url,timeout=120) as response,dest.open('wb') as stream:
                    for block in iter(lambda:response.read(131072),b''):
                        transferred+=len(block);assert transferred<2_500_000_000
                        stream.write(block)
                return dest
            flac=retrieve(download,out,item['id'],role)
            wave,sr=sf.read(flac,always_2d=True,dtype='float32')
            assert sr==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
            path=folder/(role+'.wav');sf.write(path,wave,sr,subtype='FLOAT')
            assert sha(path)==item[role+'_sha256'],'Owner-local waveform differs from locked source'
        rows.append(item)
        print('A_OWNER_STAGE',item['id'],len(rows),flush=True)
    result=dict(status='COMPLETE_A_OWNER_STAGE',rows=rows,n_items=len(rows),
        cohort_sha256=spec['cohort_sha256'],parent_stage_sha256=spec['parent_stage_sha256'],
        runtime_sha256=sha('k0-stage/result.json'),transfer_bytes=transferred,
        wall_s=time.perf_counter()-start,gpu_h=0,metric_calls=0,model_calls=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='rows'}),flush=True)
