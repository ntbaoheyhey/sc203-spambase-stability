"""Verify collected official-val outputs; never select a method or launch GPU."""
from common import *
import csv
from collections import Counter
import soundfile as sf


def main():
    ctx = launch('verify-val64', 'scripts/v16/verify_val64.py', parameters={
        'new_methods_scored': False, 'gpu_launches': 0, 'official_split': 'val'})
    guard = mutex('verify-val64')
    dest = OUT/'val64-verification'; dest.mkdir()
    root = OUT/'local-only/kaggle-val64-collected-v2/val64'
    result = read(root/'result.json'); lock = read(root/'run_lock.json')
    collection = read(OUT/'kaggle-val64/collection-v2/result.json')
    assert collection['status'] == 'collected' and collection['remote_status'] == 'COMPLETE'
    rows = result['rows']; assert result['completed'] == len(rows) == 64
    assert len({r['source_id'] for r in rows}) == 64
    assert all(r['official_split'] == 'val' for r in rows)
    assert lock['seed'] == 0 and lock['steps'] == 10 and lock['guidance'] == 1
    assert lock['vae_mode'] == 'mode' and lock['precision'] == 'float32'
    test = list(csv.DictReader((OUT/'local-only/run1400_handoff_light/manifest1400.csv').open()))
    assert not ({r['source_id'] for r in test} & {r['source_id'] for r in rows})
    pins = read(OUT/'local-only/run1400_handoff_light/config/infer_1_run_lock.json')
    verified=[]
    for row in rows:
        stop(); sid=row['sample_id']
        receipt=read(root/(sid+'-receipt.json'))
        assert receipt == row
        for branch, expected in row['hashes'].items():
            path=root/'audio'/f'{sid}_{branch}.wav'
            assert sha(path)==expected, 'H9 validation output hash mismatch'
            info=sf.info(path)
            assert info.samplerate==44100 and info.channels==2 and info.subtype=='PCM_16'
            assert info.frames in [1320960,1323000]
            verified.append(dict(sample_id=sid,branch=branch,frames=info.frames,
                                 samplerate=info.samplerate,subtype=info.subtype,**artifact(path)))
    put(dest/'verified_files.json',verified)
    put(dest/'run_lock.json',lock)
    compact={k:v for k,v in result.items() if k!='rows'}
    summary={'utc':now(),'status':'PASS','samples':64,'sources':64,'verified_wavs':len(verified),
        'official_split':'val','source_overlap_run1400':0,'new_methods_scored':False,
        'degradations':dict(Counter(a for r in rows for a in r['specifics'])),
        'generation_result':compact,'mean_inference_seconds':sum(r['seconds'] for r in rows)/64,
        'result_artifact':artifact(root/'result.json'),'run_lock_artifact':artifact(root/'run_lock.json'),
        'reservation_t4_hours':1.0,'billing':'Reservation retained until runtime/account reconciliation; no automatic GPU credit.'}
    put(dest/'result.json',summary)
    (DOCS/'VALIDATION_GENERATION.md').write_text(
        '# Official validation generation\n\n'
        'Verified 64 official-val sources, one stratified variant each, 256 PCM16 WAV hashes. '
        'No overlap with run1400 sources. The existing private lquangnhtt T4 run completed; no relaunch.\n\n'
        'Euler 10 steps, guidance 1, seed 0, float32, VAE mode, pinned code/checkpoint revisions '
        'are recorded in the run lock. One T4-hour reservation remains conservative until reconciled. '
        'No selection or new method scoring has occurred; G-R and Step0 still apply.\n\n'
        f'Evidence: `{dest}/result.json`, `verified_files.json`, `run_lock.json`.\n')
    record(ctx,'v16_verify_val64',[dest/'result.json',dest/'verified_files.json',dest/'run_lock.json',
        DOCS/'VALIDATION_GENERATION.md'],split='official_val',seed=0,status='PASS')
    print(json.dumps({k:summary[k] for k in ['status','samples','sources','verified_wavs','mean_inference_seconds']}))


if __name__ == '__main__': main()
