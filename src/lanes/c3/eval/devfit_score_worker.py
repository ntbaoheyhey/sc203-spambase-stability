"""Score hash-bound arbitrary arms on DEV_FIT; retain every failure and count."""
import hashlib
import json
from pathlib import Path
import time


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1048576),b''):h.update(block)
    return h.hexdigest()


def mounted(pin):
    from .manifest_v33 import validate_pin
    validate_pin(pin)
    hits=[p for p in (Path('/')/'kaggle/input').rglob(pin['path'])
          if p.is_file() and sha(p)==pin['sha256']]
    assert len(hits)==1,'Pinned input missing or ambiguous'
    return hits[0]


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    from .scorer_v33 import configure_runtime,Scorer
    from .manifest_v33 import validate_request,validate_audio_geometry
    from src.lanes.c3.latent.transport import validate_staged_record
    membership={r['row_id']:r for r in spec['membership']}
    assert len(membership)==len(spec['membership'])
    validate_request(spec,membership)
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    pins=configure_runtime(spec['account'],full=spec['profile']=='full')
    import numpy as np
    import soundfile as sf
    started=time.monotonic()
    engine=Scorer(pins,profile=spec['profile'])
    out=Path('c3-v33-devfit-scores');out.mkdir(exist_ok=True)
    assert not (out/'rows.jsonl').exists(),'Do not overwrite an existing score run'
    results=[];failures=[]
    for item in spec['items']:
        waves={};stage='reference_identity';current_arm=None
        try:
            reference=json.loads(mounted(item['reference_record']).read_text())
            validate_staged_record(reference,membership[item['row_id']],spec['split_lock_sha256'])
            for role in ('C','X'):
                assert item['arms'][role]['sha256']==reference[role+'_flac_sha256']
                assert item['arms'][role]['pcm_float32_sha256']==reference[role+'_pcm_float32_sha256']
            stage='audio_transport'
            for arm,pin in item['arms'].items():
                current_arm=arm;path=mounted(pin)
                wave,rate=sf.read(path,dtype='float32',always_2d=True)
                validate_audio_geometry(arm,pin,frames=wave.shape[0],channels=wave.shape[1],sample_rate=rate)
                assert np.isfinite(wave).all()
                if pin.get('pcm_float32_sha256'):
                    assert hashlib.sha256(wave.astype('<f4').tobytes()).hexdigest()==pin['pcm_float32_sha256']
                if arm=='S':assert sf.info(path).subtype=='PCM_16'
                waves[arm]=wave
        except Exception as error:
            failures.append(dict(row_id=item['row_id'],arm=current_arm,stage=stage,error_type=type(error).__name__))
            continue
        for arm in spec['candidate_arms']:
            try:
                row=engine.score(waves['C'],waves['X'],waves[arm],item=item)
                row.update(arm=arm,audio_pins=item['arms'],reference_record=item['reference_record'],
                    split_lock_sha256=spec['split_lock_sha256'],source_hashes=spec['source_hashes'],
                    request_sha256=spec['request_sha256'])
                with (out/'rows.jsonl').open('a') as stream:stream.write(json.dumps(row,allow_nan=False)+'\n')
                results.append(row)
            except Exception as error:
                failures.append(dict(row_id=item['row_id'],arm=arm,stage='metric',error_type=type(error).__name__))
        print(json.dumps(dict(event='DEV_FIT_SCORED',row_id=item['row_id'],n_rows=len(results),n_failures=len(failures))),flush=True)
    result=dict(status='COMPLETE' if not failures else 'PARTIAL_CHECKPOINT',profile=spec['profile'],
        campaign='v33',task='D.7',n_pairs_requested=len(spec['items']),n_score_rows=len(results),
        n_score_rows_requested=len(spec['items'])*len(spec['candidate_arms']),
        n_sources=len({r['source_id'] for r in results}),candidate_arms=spec['candidate_arms'],
        failures=failures,rows_sha256=sha(out/'rows.jsonl') if results else None,
        rows=results,split_lock_sha256=spec['split_lock_sha256'],request_sha256=spec['request_sha256'],
        wall_s=time.monotonic()-started,gate_eligible=False,
        scope='DEV_FIT exploration only; not E0 power or full harness certification')
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
