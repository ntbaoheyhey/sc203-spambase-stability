"""Kaggle-only audit of RIFF containers versus unchanged FLOAT sample bytes."""
import csv
import hashlib
import io
import json
import struct
import time
from pathlib import Path
from types import SimpleNamespace


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def chunks(stream):
    header=stream.read(12)
    assert header[:4]==b'RIFF' and header[8:]==b'WAVE'
    end=struct.unpack('<I',header[4:8])[0]+8
    result={}
    while stream.tell()<end:
        head=stream.read(8);assert len(head)==8
        name=head[:4].decode('ascii');size=struct.unpack('<I',head[4:])[0]
        assert name not in result and stream.tell()+size<=end
        digest=hashlib.sha256();left=size;prefix=b''
        while left:
            block=stream.read(min(left,1024*1024));assert block
            if len(prefix)<32:prefix=(prefix+block)[:32]
            digest.update(block);left-=len(block)
        result[name]=dict(bytes=size,sha256=digest.hexdigest())
        if name=='PEAK':
            assert size>=8
            result[name].update(version=struct.unpack('<I',prefix[:4])[0],timestamp=struct.unpack('<I',prefix[4:8])[0])
        if size%2:assert len(stream.read(1))==1
    assert stream.tell()==end and stream.read(1)==b''
    assert 'fmt ' in result and 'data' in result
    return result


def main(spec):
    assert Path('/kaggle/input').exists()
    for name,value in spec['source_hashes'].items():assert sha(name)==value
    # Check that container differences cannot be mistaken for sample changes.
    def fixture(stamp,data):
        parts=[(b'fmt ',b'format'),(b'PEAK',struct.pack('<II',1,stamp)),(b'data',data)]
        body=b'WAVE'+b''.join(k+struct.pack('<I',len(v))+v+(b'\0' if len(v)%2 else b'') for k,v in parts)
        return chunks(io.BytesIO(b'RIFF'+struct.pack('<I',len(body))+body))
    one,two,three=fixture(1,b'abc'),fixture(2,b'abc'),fixture(2,b'abd')
    assert one['data']==two['data'] and one['PEAK']!=two['PEAK']
    assert two['data']!=three['data'] and one['fmt ']==three['fmt ']
    from runlog import append_run,FIELDS
    start=time.monotonic();out=Path('a-seed-bytes');out.mkdir()
    parents=[p for p in Path('/kaggle/input').rglob('a-inference/result.json') if sha(p)==spec['parent_sha256']]
    assert len(parents)==1
    parent=json.loads(parents[0].read_text());assert parent['status'].startswith('COMPLETE_A_')
    wanted=['O00','O09','O10','O11','O12'];grouped={}
    rows=[r for r in parent['rows'] if r['config_id'] in wanted]
    assert len(rows)==316 and all(r['params']['vae_mode']=='mode' for r in rows)
    for row in rows:
        sid=row['source_id'];cid=row['config_id'];assert cid not in grouped.setdefault(sid,{})
        path=parents[0].parent/row['file'];assert sha(path)==row['sha256']
        with path.open('rb') as stream:parts=chunks(stream)
        grouped[sid][cid]=dict(file_sha256=row['sha256'],chunks=parts,params=row['params'])
    assert len(grouped)==64
    cfg=SimpleNamespace(mode='A_SEED_BYTES_AUDIT',persistent=False,two_gpu=False,vae_fp16=False,amp=False,
        skip_redundant=True,steps=0,solver='none',guidance=1.,seed=0,vae_mode='mode',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    summaries=[]
    for sid,entries in sorted(grouped.items()):
        tick=time.monotonic();assert set(wanted[1:])<=set(entries)
        baseline=next(iter(entries.values()))['params']
        assert all({k:v for k,v in e['params'].items() if k!='seed'}=={k:v for k,v in baseline.items() if k!='seed'} for e in entries.values())
        assert all(e['params']['seed']==wanted.index(cid) for cid,e in entries.items())
        formats={e['chunks']['fmt ']['sha256'] for e in entries.values()}
        data={e['chunks']['data']['sha256'] for e in entries.values()}
        byte_counts={e['chunks']['data']['bytes'] for e in entries.values()}
        chunk_names=set.intersection(*(set(e['chunks']) for e in entries.values()))
        changed=[name for name in sorted(chunk_names) if len({e['chunks'][name]['sha256'] for e in entries.values()})>1]
        row=dict(source_id=sid,configs=sorted(entries),all_five=set(entries)==set(wanted),
            sample_bytes_identical=len(formats)==len(data)==len(byte_counts)==1,
            container_bytes_identical=len({e['file_sha256'] for e in entries.values()})==1,
            differing_chunk_names=changed,entries=entries)
        summaries.append(row)
        append_run(out/'RUN_REGISTRY.csv',spec,cfg,dict(id=sid,source_id=sid,official_split='train'),time.monotonic()-tick,
            dict(operation='seed_riff_sample_hash_audit',config_ids=sorted(entries),audio_inference_calls=0,metric_calls=0))
    (out/'per_source.jsonl').write_text(''.join(json.dumps(r,allow_nan=False)+'\n' for r in summaries))
    result=dict(status='COMPLETE_A_SEED_BYTES_AUDIT',n_sources=64,n_files=316,
        all_five_sources=sum(r['all_five'] for r in summaries),
        all_five_identical_samples=sum(r['all_five'] and r['sample_bytes_identical'] for r in summaries),
        seeds_one_to_four_sources=64,all_available_seeds_identical_samples=sum(r['sample_bytes_identical'] for r in summaries),
        all_available_seeds_identical_containers=sum(r['container_bytes_identical'] for r in summaries),
        differing_chunk_names=sorted({n for r in summaries for n in r['differing_chunk_names']}),
        header_fixture_checks=3,official_split='train',fresh_test_accessed=False,selection=False,
        missing_baseline_sources=sorted(r['source_id'] for r in summaries if not r['all_five']),
        limitation='Four O00 outputs are original pilot files on another owner; no transport or new inference. Five-seed sample identity is directly checked for the other 60 sources.',
        inference_calls=0,metric_calls=0,wall_s=time.monotonic()-start,gpu_h=0)
    with (out/'RUN_REGISTRY.csv').open() as f:ledger=list(csv.DictReader(f))
    for row in ledger:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/a-seed-bytes/result.json'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(ledger)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
