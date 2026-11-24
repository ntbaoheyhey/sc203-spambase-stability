"""Same-owner Kaggle decision over the three frozen TRAIN screens."""
import hashlib
import json
from pathlib import Path


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists(), 'TRAIN selection is executed on Kaggle'
    for name,digest in spec['source_hashes'].items(): assert sha(name)==digest
    assert spec['models']==['htdemucs','scnet_small','melband_kj']
    rows=[]
    for pin in spec['screens']:
        assert pin['platform_status']=='COMPLETE' or (
            pin['platform_status']=='CANCEL_ACKNOWLEDGED' and
            pin['complete_worker_evidence_accepted'] is True and pin['separator']=='melband_kj')
        if 'metadata_result_file' in pin:
            assert pin['separator']=='melband_kj' and pin['metadata_result_file']=='melband-result.json'
            hits=[Path(pin['metadata_result_file'])]
            assert sha(hits[0])==pin['result_sha256']
        else:
            hits=[p for p in Path('/kaggle/input').rglob('v29-train-screen/result.json') if sha(p)==pin['result_sha256']]
        assert len(hits)==1
        path=hits[0]; result=json.loads(path.read_text())
        assert result['status']=='COMPLETE_V29_TRAIN_SCREEN' and result['separator']==pin['separator']
        assert result['source_ids']==spec['source_ids'] and result['n_sources']==24
        assert result['cohort_sha256']==spec['cohort_sha256'] and result['prereg_sha256']==spec['prereg_sha256']
        assert result['new_test_compute'] is False and result['official_split']=='train' and result['seed']==20261118
        assert [r['source_id'] for r in result['rows']]==spec['source_ids']
        envs=[]
        for env_pin in pin['environments']:
            env_path=path.parent/env_pin['filename']; assert sha(env_path)==env_pin['sha256']
            env=json.loads(env_path.read_text()); assert env['source_hashes']==result['source_hashes']
            envs.append(env)
        assert len(envs)==2 and envs[0]['settings']==envs[1]['settings']
        settings=envs[0]['settings']
        assert settings['seed']==20261118 and settings['precision']=='float32'
        assert settings['batch_size']==1 and settings['shifts']==0 and not settings['tta'] and not settings['tf32']
        screen=result['screen']
        assert set(screen['gates'])=={'coverage','native_resum','consistency','no_vocal_leakage','monotonicity','cost','hardware'}
        assert all(type(v) is bool for v in screen['gates'].values())
        assert screen['passed']==all(screen['gates'].values())
        assert screen['failed_gates']==[k for k,v in screen['gates'].items() if not v]
        if screen['passed']:
            assert screen['calibration_f_s']==screen['statistics']['consistency_p95']
        else:
            assert screen['calibration_f_s'] is None
        rows.append(dict(separator=pin['separator'],result_sha256=pin['result_sha256'],
            kernel_ref=pin['kernel_ref'],screen=screen,settings=settings,
            source_hashes=result['source_hashes'],gpu_names=screen['statistics']['gpu_names'],
            platform_status=pin['platform_status'],worker_status=result['status']))
    assert [r['separator'] for r in rows]==spec['models']
    selected=[r['separator'] for r in rows if r['screen']['passed']]
    hardware={tuple(r['gpu_names']) for r in rows}
    same_hardware=len(hardware)==1 and all(len(x)==1 for x in hardware)
    allowed=len(selected)>=2 and same_hardware
    out=Path('v29-train-selection');out.mkdir(exist_ok=False)
    receipt=dict(status='COMPLETE_V29_TRAIN_SELECTION',cohort_sha256=spec['cohort_sha256'],
        prereg_sha256=spec['prereg_sha256'],source_ids=spec['source_ids'],n_sources=24,
        candidates=rows,selected_models=selected,selected_n=len(selected),same_hardware=same_hardware,
        calibration={r['separator']:r['screen']['calibration_f_s'] for r in rows if r['screen']['passed']},
        test_launch_allowed=allowed,new_test_compute=False,
        verdict=None if allowed else 'SEPARATOR_FLOOR_TOO_HIGH',
        subreason=None if allowed else 'TRAIN_SELECTION_INSUFFICIENT',
        selection_rule='All candidates passing every preregistered screen, minimum two; no ranking',
        model_calls=0,metric_calls=0,source_hashes=spec['source_hashes'])
    (out/'result.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(status=receipt['status'],selected_models=selected,test_launch_allowed=allowed,
        verdict=receipt['verdict'],subreason=receipt['subreason'])),flush=True)


if __name__=='__main__': raise RuntimeError('Use committed package spec')
