"""Verify completed listening V references without generating/scoring B1."""
from common import *
import numpy as np
import soundfile as sf
import io


def main():
    ctx=launch('listening-roundtrip-verification-v2',__file__,parameters=dict(
        sources=26,new_methods_scored=False,new_gpu_hours=0,
        pcm_error_bound=1/32768,export_check='same float32 libsndfile PCM16 path',
        initial_fail='float64 floor is not an exact model of float32 libsndfile conversion'))
    dest=OUT/'listening-roundtrip-verification-v2';dest.mkdir()
    parent=OUT/'listening-vae-roundtrip/result.json';source=read(parent)
    assert source['status']=='COMPLETE' and source['sources']==26
    selected=read('outputs/v15_20261107T234821Z/listening/selection.json')['rows']
    expected={row['id']:row for row in selected}
    assert len(expected)==26
    put(dest/'intent.json',dict(utc=now(),parent=artifact(parent),parameters=ctx['parameters']))
    checks=[];seen=set()
    for pin in source['receipts']:
        stop();assert sha(pin['path'])==pin['sha256'],'H9 receipt hash mismatch'
        row=read(pin['path']);sid=row['sample_id']
        assert sid in expected and sid not in seen;seen.add(sid)
        assert row['source_id']==expected[sid]['source_id'] and row['official_split']=='train'
        for field in ['waveform','pcm16']:
            assert sha(row[field]['path'])==row[field]['sha256'],'H9 output hash mismatch'
        wave=np.load(row['waveform']['path'],allow_pickle=False)
        pcm,sr=sf.read(row['pcm16']['path'],dtype='int16',always_2d=True)
        assert wave.shape==(2,1320960) and pcm.shape==(1320960,2)
        assert np.isfinite(wave).all() and sr==44100
        predicted=np.clip(np.floor(np.clip(wave.T.astype(np.float64),-1,1)*32768),-32768,32767).astype(np.int16)
        buffer=io.BytesIO()
        sf.write(buffer,np.clip(wave.T,-1,1),44100,format='WAV',subtype='PCM_16')
        buffer.seek(0);exported,_=sf.read(buffer,dtype='int16',always_2d=True)
        match=np.array_equal(pcm,exported)
        error=float(np.max(abs(pcm.astype(np.float64)/32768-np.clip(wave.T,-1,1))))
        checks.append(dict(sample_id=sid,source_id=row['source_id'],
            pcm16_export_exact=match,pcm16_sha256=row['pcm16']['sha256'],
            analytic_quantization_bound_pass=error<=1/32768,
            max_abs_quantization_error=error,
            float64_floor_disagreements=int(np.sum(pcm!=predicted)),
            float_sha256=row['waveform']['sha256'],frames=len(pcm),
            out_of_range_fraction=float(np.mean(abs(wave)>1))))
    assert seen==set(expected)
    result=dict(utc=now(),status='PASS' if all(r['pcm16_export_exact'] and r['analytic_quantization_bound_pass'] for r in checks) else 'FAIL',
        expected=26,completed=len(checks),official_split='train',device='cpu',
        new_gpu_hours=0,B1_rendered=False,new_methods_scored=False,
        source_receipt=artifact(parent),checks=checks,libsndfile=sf.__libsndfile_version__,
        original_failed_audit=artifact(OUT/'listening-roundtrip-verification/result.json'),
        correction='Incorrect exact float64-floor assertion replaced by float32 export replay and an independent one-LSB quantization bound; audio unchanged.',
        listening_delivery_status='NOT_READY: B1 gate and final package QA remain open')
    put(dest/'result.json',result)
    record(ctx,'v16_listening_roundtrip_verification_v2',[dest/'intent.json',dest/'result.json'],
        status=result['status'],split='official_train_listening_only',seed=0)
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}))
    assert result['status']=='PASS'


if __name__=='__main__':main()
