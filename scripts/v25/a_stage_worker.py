"""Owner-local copies of locked Phase A inputs and pinned runtime on Kaggle."""
import hashlib,json,shutil,tarfile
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
    archive_pin=spec['offline_wheel_archive']
    archives=[p for p in Path('/kaggle/input').rglob('offline-wheels.bin') if p.stat().st_size==archive_pin['archive_bytes'] and sha(p)==archive_pin['archive_sha256']]
    assert len(archives)==1
    wheel_root=Path('owner-wheels');wheel_root.mkdir()
    with tarfile.open(archives[0]) as tar:
        for member in tar.getmembers():
            assert not Path(member.name).is_absolute() and '..' not in Path(member.name).parts
            assert member.isfile() or member.isdir()
        tar.extractall(wheel_root,filter='data')
    for pin in spec['runtime']['wheels']['files']:
        found=[p for p in wheel_root.rglob(pin['filename']) if p.stat().st_size==pin['size'] and sha(p)==pin['sha256']]
        assert len(found)==1
    if spec.get('reuse_runtime_sha256'):
        matches=[p for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p)==spec['reuse_runtime_sha256']]
        assert len(matches)==1
        root=matches[0].parent
        for pin in json.loads(matches[0].read_text())['assets']:
            assert sha(root/pin['path'])==pin['sha256']
        for pin in spec['runtime']['wheels']['files']:
            assert sha(root/'wheels'/pin['filename'])==pin['sha256']
        shutil.copytree(root,'k0-stage')
    else:
        stage(dict(spec['runtime'],items=[],provenance={},cohort_sha256=spec['cohort_sha256'],
            offline_wheel_root=str(wheel_root),require_offline_wheels=True))
    out=Path('a-stage');out.mkdir();rows=[];transferred=0
    checkpoints={};checkpoint_root=None;reused=0
    if spec.get('checkpoint'):
        pin=spec['checkpoint'];matches=[p for p in Path('/kaggle/input').rglob('checkpoint.json') if sha(p)==pin['sha256']]
        assert len(matches)==1
        checkpoint=json.loads(matches[0].read_text());checkpoint_root=matches[0].parent
        assert checkpoint['source_ref']==pin['source_ref'] and checkpoint['source_checkpoint_sha256']==pin['source_checkpoint_sha256']
        checkpoints={r['id']:r for r in checkpoint['rows']};assert len(checkpoints)==pin['n_items']
    dataset='amaai-lab/SonicMasterDataset';revision=spec['revision']
    for item in spec['rows']:
        row=dict(item)
        if item['id'] in checkpoints:
            prior=checkpoints[item['id']]
            assert all(prior[k]==item[k] for k in ['id','source_id','global_index','prompt','alt_prompt','clip_start','clip_end','C_pcm_sha256','X_pcm_sha256','X_flac_sha256'])
            folder=out/'audio'/item['id'];folder.mkdir(parents=True)
            for role in ['C','X']:
                src=checkpoint_root/(item['id']+'_'+role+'.wav')
                assert sha(src)==prior[role+'_sha256']
                wave,sr=sf.read(src,always_2d=True,dtype='float32')
                assert sr==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
                assert hashlib.sha256(np.asarray(wave,dtype='<f4').tobytes(order='C')).hexdigest()==item[role+'_pcm_sha256']
                dst=folder/(role+'.wav');shutil.copyfile(src,dst)
                assert sha(dst)==prior[role+'_sha256']
                row.update({role+'_parent_file_sha256':item[role+'_sha256'],role+'_sha256':sha(dst),
                    role+'_file':str(dst.relative_to(out)),role+'_flac_sha256':prior[role+'_flac_sha256']})
            row['reused_from']=pin['source_ref'];rows.append(row);reused+=1
            with (out/'per_item.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
            print('A_CHECKPOINT_REUSED',item['id'],len(rows),flush=True)
            continue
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
            pcm=hashlib.sha256(np.asarray(wave,dtype='<f4').tobytes(order='C')).hexdigest()
            assert pcm==item[role+'_pcm_sha256'],'Canonical PCM differs from locked source'
            if role=='X':
                assert sha(flac)==item['X_flac_sha256'],'Pinned compressed X differs from locked source'
            path=folder/(role+'.wav');sf.write(path,wave,sr,subtype='FLOAT')
            decoded,rate=sf.read(path,always_2d=True,dtype='float32')
            assert rate==sr and np.array_equal(wave,decoded)
            row[role+'_parent_file_sha256']=item[role+'_sha256']
            row[role+'_sha256']=sha(path)
            row[role+'_file']=str(path.relative_to(out))
            row[role+'_flac_sha256']=sha(flac)
        rows.append(row)
        with (out/'per_item.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
        print('A_OWNER_STAGE',item['id'],len(rows),flush=True)
    result=dict(status='COMPLETE_A_OWNER_STAGE',rows=rows,n_items=len(rows),
        cohort_sha256=spec['cohort_sha256'],parent_stage_sha256=spec['parent_stage_sha256'],
        identity_result_sha256=spec['identity_result_sha256'],
        canonical_pcm='interleaved stereo little-endian float32 C order; 1323000 frames, 44100 Hz',
        runtime_sha256=sha('k0-stage/result.json'),transfer_bytes=transferred,
        checkpoint_items_reused=reused,downloaded_items=len(rows)-reused,
        wall_s=time.perf_counter()-start,gpu_h=0,metric_calls=0,model_calls=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='rows'}),flush=True)
