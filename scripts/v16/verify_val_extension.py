"""Verify all additional validation WAVs and generate a separate pinned manifest."""
from common import *
import soundfile as sf
from b1_official_plan import EXPECTED_FRAMES,SUPPORT,load_plan,committed_json
from b1_val_extension import PLAN,combine,POLICY


def main():
    ctx=launch('val-extension-verification',__file__,parameters=dict(additional_samples=8,files=32,metrics=0,new_gpu_hours=0))
    dest=OUT/'val-extension-verification';dest.mkdir()
    base=load_plan('validation');plan,pp=committed_json(PLAN)
    original={r['source_id']:r for r in base['rows']}
    generation=OUT/'val-extension-mps';download=OUT/'val-extension-parquet'
    result=read(generation/'result.json');assert result['status']=='COMPLETE' and result['samples']==8
    evidence=[artifact(generation/'result.json'),artifact(generation/'run_lock.json'),artifact(download/'result.json')]
    rows=[];verified=[]
    for expected in plan['added']:
        sid=expected['id'];rp=generation/(sid+'-receipt.json');receipt=read(rp)
        assert receipt['sample_id']==sid and receipt['source_id']==expected['source_id'] and receipt['official_split']=='val'
        assert receipt['run_lock']==artifact(generation/'run_lock.json')
        evidence.extend([artifact(rp),receipt['download_receipt']])
        audio={}
        for branch,pin in receipt['files'].items():
            assert artifact(pin['path'])==pin
            info=sf.info(pin['path'])
            assert info.frames==EXPECTED_FRAMES[branch] and info.samplerate==44100 and info.channels==2 and info.subtype=='PCM_16'
            audio[branch]=dict(pin,original_frames=info.frames,common_prefix_frames=SUPPORT,
                sample_rate=info.samplerate,channels=info.channels,subtype=info.subtype)
            verified.append(dict(sample_id=sid,branch=branch,**audio[branch]))
        rows.append(dict(sample_id=sid,source_id=expected['source_id'],variant=sid.split('_')[1],
            official_split='val',scope='official_val',prompt=expected['prompt'],attributes=expected['specifics'],
            group={1:'Single',2:'Double',3:'Triple'}[len(expected['specifics'])],
            outer_fold=original[expected['source_id']]['outer_fold'],device='MPS float32',audio=audio))
    joined=combine(base,plan,rows)
    from audit_val_normalizer_coverage import diagnose
    coverage=diagnose(joined['selection_rows'],plan['folds'])
    assert not any(r['missing_normalizers'] for r in coverage)
    manifest=dict(utc=now(),status='PASS',plan=pp,policy=artifact(POLICY),additional_samples=8,
        samples=72,sources=64,rows=rows,evidence=evidence,numeric_normalizers_verified=False)
    put(dest/'manifest.json',manifest);put(dest/'verified_files.json',verified);put(dest/'coverage.json',coverage)
    summary=dict(utc=now(),status='PASS',additional_files=len(verified),additional_samples=8,samples=72,sources=64,
        old_samples_unchanged=True,source_folds_unchanged=True,test_source_overlap=0,metadata_missing_cells=0,
        numeric_normalizers_verified=False,metrics_computed=False,new_gpu_hours=0)
    put(dest/'result.json',summary)
    record(ctx,'v16_val_extension_verification',[dest/'manifest.json',dest/'verified_files.json',dest/'coverage.json',dest/'result.json'],
        status='PASS',split='official_val',seed=0)
    print(json.dumps(summary))


if __name__=='__main__':main()
