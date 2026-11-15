"""Canonical PCM identities and an independent FLOAT WAV round-trip check."""
import hashlib,json,struct,tempfile,time
from pathlib import Path


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def chunks(path):
    data=Path(path).read_bytes();offset=12;result=[]
    assert data[:4]==b'RIFF' and data[8:12]==b'WAVE'
    while offset+8<=len(data):
        name=data[offset:offset+4].decode('ascii');size=struct.unpack('<I',data[offset+4:offset+8])[0]
        payload=data[offset+8:offset+8+size]
        row=dict(name=name,size=size,sha256=hashlib.sha256(payload).hexdigest())
        if name=='PEAK':row['version'],row['timestamp']=struct.unpack('<II',payload[:8])
        result.append(row);offset+=8+size+(size%2)
    return result


def main(spec):
    assert Path('/kaggle/input').exists()
    import numpy as np
    import soundfile as sf
    start=time.perf_counter();out=Path('a-identity');out.mkdir()
    matches=[p for p in Path('/kaggle/input').rglob('a-stage/result.json') if sha(p)==spec['stage_sha256']]
    assert len(matches)==1
    parent=json.loads(matches[0].read_text());rows=[];roundtrips=[]
    for item in parent['rows']:
        row=dict(item)
        for role in ['C','X']:
            path=matches[0].parent/item[role+'_file'];assert sha(path)==item[role+'_sha256']
            wave,sr=sf.read(path,dtype='float32',always_2d=True);assert sr==44100 and wave.shape==(1323000,2)
            pcm=hashlib.sha256(np.asarray(wave,dtype='<f4').tobytes(order='C')).hexdigest()
            row[role+'_pcm_sha256']=pcm
            if len(rows)<2:
                with tempfile.TemporaryDirectory(dir='/kaggle/temp') as d:
                    target=Path(d)/'roundtrip.wav';sf.write(target,wave,sr,subtype='FLOAT')
                    decoded,_=sf.read(target,dtype='float32',always_2d=True)
                    result=dict(item_id=item['id'],role=role,original_sha256=sha(path),roundtrip_sha256=sha(target),
                        pcm_identical=np.array_equal(wave,decoded),original_chunks=chunks(path),roundtrip_chunks=chunks(target))
                    assert result['pcm_identical'];roundtrips.append(result)
        rows.append(row)
    result=dict(status='COMPLETE_A_CANONICAL_PCM_IDENTITIES',n_items=len(rows),rows=rows,roundtrip_fixtures=roundtrips,
        canonical_pcm='interleaved stereo little-endian float32 C order; 1323000 frames, 44100 Hz',
        cohort_sha256=parent['cohort_sha256'],stage_sha256=spec['stage_sha256'],wall_s=time.perf_counter()-start,
        gpu_h=0,inference_calls=0,metric_calls=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(status=result['status'],n_items=len(rows),roundtrip_pcm_equal=all(r['pcm_identical'] for r in roundtrips),
        roundtrip_file_equal=sum(r['original_sha256']==r['roundtrip_sha256'] for r in roundtrips))),flush=True)
