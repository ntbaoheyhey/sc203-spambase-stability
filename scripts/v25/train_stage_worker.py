"""Revision-checked selected C audio on Kaggle; no model or metric execution."""
import hashlib
import json
from pathlib import Path
import shutil
import time
from urllib.parse import urlencode,urlparse
import urllib.request
from urllib.error import HTTPError, URLError


class RetrievalFailed(RuntimeError):
    def __init__(self,record):
        super().__init__('Bounded retrieval failed; see network-events.jsonl')
        self.record=record


def retrieve(operation,out,item_id,phase):
    """Retry transient transport only; never retry metadata/hash assertions."""
    for attempt in range(1,6):
        try:
            return operation(attempt)
        except (URLError,TimeoutError,ConnectionError) as exc:
            status=getattr(exc,'code',None)
            if isinstance(exc,HTTPError) and status not in [408,429,500,502,503,504]:
                raise
            record=dict(item_id=item_id,phase=phase,request_attempt=attempt,
                        error_type=type(exc).__name__,http_status=status)
            with (out/'network-events.jsonl').open('a') as stream:
                stream.write(json.dumps(record)+'\n')
            print('TRANSIENT_RETRIEVAL',json.dumps(record),flush=True)
            if attempt==5:raise RetrievalFailed(record) from None
            time.sleep(min(160,10*2**(attempt-1)))


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    import soundfile as sf
    started=time.perf_counter();out=Path('train-stage');out.mkdir();rows=[];used=0;reused=0
    dataset='amaai-lab/SonicMasterDataset';revision=spec['dataset_revision']
    reusable={};reuse_base=None
    if spec.get('reuse_result_sha256'):
        matches=[p for p in Path('/kaggle/input').rglob('train-stage/result.json') if sha(p)==spec['reuse_result_sha256']]
        assert len(matches)==1
        previous=json.loads(matches[0].read_text());reuse_base=matches[0].parent
        assert previous['status']=='COMPLETE_VERIFIED_TRAIN_C' and previous['n_sources']==4
        assert previous['pool_sha256']==spec['pool_sha256'] and previous['dataset_revision']==revision
        reusable={r['source_id']:r for r in previous['rows']}
    for item in spec['items']:
        assert item['official_split']=='train'
        if item['source_id'] in reusable:
            prior=reusable[item['source_id']]
            assert all(prior[k]==v for k,v in item.items())
            folder=out/item['id'];folder.mkdir();src=reuse_base/prior['C_file']
            assert sha(src)==prior['C_sha256'] and sha(src.with_suffix('.flac'))==prior['flac_sha256']
            shutil.copyfile(src,folder/'C.wav');shutil.copyfile(src.with_suffix('.flac'),folder/'C.flac')
            info=sf.info(folder/'C.wav');assert (info.frames,info.samplerate,info.channels)==(1323000,44100,2)
            row=dict(prior,reused_from=spec['reuse_ref'],eligible_for_cohort=True);rows.append(row);reused+=1
            with (out/'per_item.jsonl').open('a') as stream:stream.write(json.dumps(row)+'\n')
            print('REUSED_C',item['id'],len(rows),flush=True)
            continue
        query=urlencode(dict(dataset=dataset,config='default',split='train',
                             offset=item['global_index'],length=1))
        def metadata_request(_attempt):
            with urllib.request.urlopen('https://datasets-server.huggingface.co/rows?'+query,timeout=60) as response:
                return json.load(response)
        try:
            data=retrieve(metadata_request,out,item['id'],'metadata')
        except RetrievalFailed as exc:
            row=dict(item,revision=revision,eligible_for_cohort=False,
                rejection_reason='retrieval_failed',retrieval_error=exc.record)
            rows.append(row)
            with (out/'per_item.jsonl').open('a') as stream:stream.write(json.dumps(row)+'\n')
            continue
        wrapped=data['rows'][0];raw=wrapped['row'];meta=raw['meta']
        meta=json.loads(meta) if isinstance(meta,str) else meta
        assert wrapped['row_idx']==item['global_index'] and str(raw['id'])==item['id']
        assert str(meta['source_id'])==item['source_id'] and meta['split']=='train'
        assert meta['prompt']==item['prompt'] and meta['clip_start']==item['clip_start'] and meta['clip_end']==item['clip_end']
        url=raw['gt_flac'][0]['src'];parts=urlparse(url)
        prefix=f'/cached-assets/{dataset}/--/{revision}/--/default/train/{item["global_index"]}/gt_flac/'
        assert parts.scheme=='https' and parts.netloc=='datasets-server.huggingface.co' and parts.path.startswith(prefix), 'Unpinned cached audio; no fallback'
        folder=out/item['id'];folder.mkdir();flac=folder/'C.flac'
        def audio_request(attempt):
            nonlocal used
            temporary=folder/f'C-download-{attempt}.flac'
            with urllib.request.urlopen(url,timeout=120) as response,temporary.open('wb') as stream:
                for block in iter(lambda:response.read(131072),b''):
                    used+=len(block)
                    assert used<=spec['max_transfer_bytes'],'Byte budget exhausted'
                    stream.write(block)
            shutil.copyfile(temporary,flac)
        try:
            retrieve(audio_request,out,item['id'],'audio')
        except RetrievalFailed as exc:
            row=dict(item,revision=revision,eligible_for_cohort=False,
                rejection_reason='retrieval_failed',retrieval_error=exc.record)
            rows.append(row)
            with (out/'per_item.jsonl').open('a') as stream:stream.write(json.dumps(row)+'\n')
            continue
        info=sf.info(flac)
        header=(info.frames,info.samplerate,info.channels)
        if header!=(1323000,44100,2):
            # Keep the exact candidate pool and raw evidence. A candidate that
            # fails the pre-existing header gate cannot enter K1/A cohorts.
            row=dict(item,revision=revision,flac_file=str(flac.relative_to(out)),
                flac_sha256=sha(flac),flac_bytes=flac.stat().st_size,
                frames=info.frames,sample_rate=info.samplerate,channels=info.channels,
                original_subtype=info.subtype,eligible_for_cohort=False,
                rejection_reason='header_mismatch_expected_1323000_44100_2')
            rows.append(row)
            with (out/'per_item.jsonl').open('a') as stream:stream.write(json.dumps(row)+'\n')
            print('INELIGIBLE_HEADER',item['id'],header,len(rows),flush=True)
            continue
        wave,rate=sf.read(flac,dtype='float32',always_2d=True)
        assert np.isfinite(wave).all();wav=folder/'C.wav';sf.write(wav,wave,rate,subtype='FLOAT')
        row=dict(item,revision=revision,C_file=str(wav.relative_to(out)),C_sha256=sha(wav),
                 C_bytes=wav.stat().st_size,flac_sha256=sha(flac),flac_bytes=flac.stat().st_size,
                 frames=info.frames,sample_rate=info.samplerate,channels=info.channels,
                 original_subtype=info.subtype,export_subtype='FLOAT',eligible_for_cohort=True)
        rows.append(row)
        with (out/'per_item.jsonl').open('a') as stream:stream.write(json.dumps(row)+'\n')
        print('STAGED_C',item['id'],len(rows),flush=True)
    eligible=sum(r['eligible_for_cohort'] for r in rows)
    assert len(rows)==len(spec['items']) and len({r['source_id'] for r in rows})==len(rows)
    result=dict(status='COMPLETE_VERIFIED_TRAIN_C' if eligible==len(rows) else 'COMPLETE_AUDITED_TRAIN_C',
        rows=rows,n_sources=len(rows),n_eligible=eligible,n_ineligible=len(rows)-eligible,
        cohort_header_gate=dict(frames=1323000,sample_rate=44100,channels=2),
        pool_sha256=spec['pool_sha256'],dataset_revision=revision,transfer_bytes=used,
        reused_sources=reused,downloaded_sources=len(rows)-reused,
        wall_s=time.perf_counter()-started,gpu_h=0,metric_calls=0,model_calls=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='rows'}),flush=True)
