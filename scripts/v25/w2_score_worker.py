"""Apply TRAIN-locked ears to the descriptive panel; no threshold fitting."""
import csv
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists(),'Kaggle-only scoring'
    import numpy as np
    import soundfile as sf
    import torch
    from artifact_features import basic_compare,pitch_profile,pitch_compare
    from detectors import comb_features
    from ear_transport import HeadroomVisqol
    from w2_w4_stats import ear_decision
    from runlog import append_run,FIELDS
    torch.set_num_threads(2)
    start=time.monotonic();out=Path('w2-score');out.mkdir()
    for name,digest in spec['source_hashes'].items():
        assert sha(name)==digest
    roots=[p for p in Path('/kaggle/input').rglob('w1-audio/result.json') if sha(p)==spec['w1_sha256']]
    assert len(roots)==1
    parent=json.loads(roots[0].read_text())
    assert parent['n_items']==192 and parent['sample_sha256']==spec['sample_sha256']
    assert parent['engine']=='EXACT' and parent['vae_precision']=='FP32'
    items={r['item_id']:r for r in parent['rows']}
    sample={r['sample_id']:r for r in spec['sample']}
    code=spec['code'];assert code in [f'E{i}' for i in range(1,10)]
    quality=HeadroomVisqol(spec['visqol'],out)
    stem_root=None;stems={}
    if code in ['E1','E2']:
        assert spec.get('stems_result_sha256')
        hits=[p for p in Path('/kaggle/input').rglob('w2-stems/result.json') if sha(p)==spec['stems_result_sha256']]
        assert len(hits)==1
        stem_root=hits[0].parent;payload=json.loads(hits[0].read_text())
        assert payload['w1_sha256']==spec['w1_sha256']
        stems={(r['item_id'],r['arm']):r for r in payload['rows']}
    cfg=SimpleNamespace(mode='W2_TRAIN_LOCKED_CPU',persistent=True,two_gpu=False,vae_fp16=False,amp=False,
                        skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261116,
                        vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    originals={};checks=[];count=0
    def write(name,row):
        with (out/name).open('a') as f:
            f.write(json.dumps(row,allow_nan=False)+'\n')
    for entry in spec['entries']:
        item=items[entry['item_id']];metadata=sample[entry['item_id']]
        assert item['source_id']==metadata['source_id']
        domain=metadata['vocal_class'];validation=spec['validation_domains'].get(domain)
        waves={}
        if validation is not None:
            for arm in ['C','X','V','Cv','S']:
                pin=item['arms'][arm];path=roots[0].parent/pin['file']
                assert sha(path)==pin['sha256'] and pin['valid_frames']>=1320960
                wave,sr=sf.read(path,dtype='float64',always_2d=True)
                assert sr==44100 and wave.shape==(1323000,2) and np.isfinite(wave).all()
                if code in ['E1','E2']:
                    stem=stems[(item['item_id'],arm)]
                    assert stem['audio_sha256']==pin['sha256']
                    path=stem_root/stem['stems_file'];assert sha(path)==stem['stems_sha256']
                    with np.load(path,allow_pickle=False) as data:
                        wave=data['vocals' if code=='E1' else 'drums'].T.astype(np.float64)
                waves[arm]=wave[:1320960]
        reference_profile=None
        if code=='E1' and validation is not None:
            reference_profile=pitch_profile(waves['C'])
        for arm in ['X','V','Cv','S']:
            tick=time.monotonic();features={};scores={};eligible=validation is not None
            if eligible:
                candidate,reference=waves[arm],waves['C']
                if code=='E1':
                    primary=pitch_compare(pitch_profile(candidate),reference_profile)
                elif code=='E9':
                    value=comb_features(candidate,reference)
                    primary=dict(available=bool(value['valid_windows']),score=value['summary']['target_excess'])
                else:
                    primary=basic_compare(candidate,reference,codes=[code])[code]
                q=quality.compare(candidate,reference)
                features={'primary_DSP':primary,'ViSQOL_shared_headroom':q}
                scores={'primary_DSP':primary.get('score') if primary.get('available') else None,
                        'ViSQOL_shared_headroom':q['score']}
            for ear in ['primary_DSP','ViSQOL_shared_headroom']:
                calibration=validation['ears'][ear]['calibration'][code] if eligible else {}
                adopted=eligible and code in validation['ears'][ear]['accepted_codes']
                score=scores.get(ear)
                if score is not None and not np.isfinite(score):
                    score=None
                decision=ear_decision(score,calibration,adopted,eligible)
                row=dict(item_id=item['item_id'],source_id=item['source_id'],repeat_id=entry.get('repeat_id'),
                         arm=arm,code=code,ear=ear,score=score,**decision,present=None,
                         pair_validated=bool(eligible and validation['pair_eligible']),
                         ear_adopted=bool(adopted),eligible=bool(eligible),domain=domain,
                         unavailable_reason=None if eligible else 'domain_not_validated_on_TRAIN',
                         vocal_class=domain,input_group=metadata['input_group'],
                         audio_sha256=item['arms'][arm]['sha256'],reference_sha256=item['arms']['C']['sha256'],
                         common_frames=1320960,trim_frames=2040,features=features.get(ear),
                         threshold=calibration.get('threshold'),
                         validation_sha256=validation['validation_sha256'] if eligible else None)
                # Compare measurement payloads, not elapsed time or repeat identity.
                key=(row['item_id'],arm,ear)
                payload={k:v for k,v in row.items() if k!='repeat_id'}
                if entry.get('repeat_id'):
                    assert key in originals
                    identical=originals[key]==payload
                    checks.append(dict(item_id=row['item_id'],arm=arm,ear=ear,repeat_id=entry['repeat_id'],identical=identical))
                    assert identical,'W2 independent repeat drift'
                else:
                    assert key not in originals
                    originals[key]=payload
                write('per_ear.jsonl',row);count+=1
            append_run(out/'RUN_REGISTRY.csv',spec,cfg,
                       dict(id=item['item_id']+':'+arm+':'+str(entry.get('repeat_id') or 'original'),source_id=item['source_id'],official_split='test'),
                       time.monotonic()-tick,dict(operation='W2_TRAIN_locked_ear_scoring',code=code,arm=arm,
                                                 domain=domain,eligible=eligible,threshold_fitting=False,
                                                 method_selection=False,independent_repeat=bool(entry.get('repeat_id'))))
        print('W2_SCORED',code,item['item_id'],entry.get('repeat_id'),flush=True)
    with (out/'RUN_REGISTRY.csv').open() as f:
        rows=list(csv.DictReader(f))
    for row in rows:
        row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/w2-score/per_ear.jsonl'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    (out/'repeat_checks.json').write_text(json.dumps(checks,indent=2)+'\n')
    result=dict(status='COMPLETE_W2_RAW_SCORES',code=code,n_entries=len(spec['entries']),n_rows=count,
                n_originals=len({r['item_id'] for r in spec['entries'] if not r.get('repeat_id')}),
                n_repeat_values=len(checks),repeats_identical=all(r['identical'] for r in checks),
                per_ear_sha256=sha(out/'per_ear.jsonl'),sample_sha256=spec['sample_sha256'],
                repeats_sha256=spec['repeats_sha256'],validation_domains=spec['validation_domains'],
                final_presence_status='PENDING_INDEPENDENT_PAIR_AGREEMENT',threshold_fitting=False,
                method_selection=False,official_split='test_description_only',wall_s=time.monotonic()-start,gpu_h=0)
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
