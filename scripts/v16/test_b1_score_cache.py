"""Tamper controls over fabricated cache records; no audio or metric run."""
from common import *
import copy
from dataclasses import asdict
from b1_selection_transform import SelectionConfig
from b1_selection_cv import BRANCHES
from b1_score_cache import validate_bundle, hash_value, RUNTIME_PINS


def fixture(alpha=.5):
    config=SelectionConfig('route',alpha,3,5,10)
    rows=[dict(sample_id=f'fake-{i}',source_id=f'fake-source-{i}',official_split='synthetic',attributes=['dark']) for i in range(4)]
    pins={r['sample_id']:{b:hash_value([r['sample_id'],b]) for b in ('X','V','S','C')} for r in rows}
    runtime={k:hash_value(k) for k in RUNTIME_PINS}
    runtime.update(support_frames=4096,sample_rate=44100,channels=2,pcm_subtype='PCM_16')
    scores={b:{r['sample_id']:dict(ssim=.6,pq=7.,kl=1.,errors={'dark':.1}) for r in rows} for b in BRANCHES}
    bundle=dict(schema=1,scope='synthetic',manifest_sha256=hash_value(rows),config=asdict(config),
        input_pins=pins,runtime=runtime,scores=scores,receipts={})
    for branch in BRANCHES:
        bundle['receipts'][branch]={}
        for row in rows:
            sid=row['sample_id']
            cfg=(dict(baseline=branch) if branch in ('X','S') else dict(config=asdict(config),resolved_variant=branch))
            render=dict(config_sha256=hash_value(cfg),
                transform_inputs_sha256=hash_value({b:pins[sid][b] for b in ('X','V','S')}),
                runtime_sha256=hash_value(runtime),pcm_sha256=hash_value([sid,'S' if alpha==0 and branch!='X' else branch]))
            metric=dict(render_receipt_sha256=hash_value(render),audio_pcm_sha256=render['pcm_sha256'],
                clean_input_sha256=pins[sid]['C'],runtime_sha256=hash_value(runtime),score_sha256=hash_value(scores[branch][sid]))
            bundle['receipts'][branch][sid]=dict(render=render,metric=metric)
    args=dict(rows=rows,config=config,input_pins=copy.deepcopy(pins),runtime=copy.deepcopy(runtime),scope='synthetic')
    return bundle,args


def main():
    ctx=launch('b1-score-cache-controls',__file__,parameters=dict(scope='synthetic_only',
        no_audio_or_dataset=True,real_trials=0,identity_binding_not_execution_proof=True))
    dest=OUT/'b1-score-cache-controls';dest.mkdir()
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],implementation=artifact('scripts/v16/b1_score_cache.py')))
    bundle,args=fixture();before=copy.deepcopy(bundle)
    table,receipt=validate_bundle(bundle,**args)
    checks=[]
    def check(name,condition):checks.append(dict(name=name,passed=bool(condition)))
    def rejected(name,mutate):
        item=copy.deepcopy(bundle); mutate(item)
        try:validate_bundle(item,**args);ok=False
        except (ValueError,RuntimeError,TypeError):ok=True
        check(name,ok)
    check('valid_fixture_bound',receipt['samples']==4 and receipt['bundle_sha256']==hash_value(bundle))
    table['S']['fake-0']['pq']=-1
    check('returned_scores_cannot_mutate_cache',bundle==before)
    rejected('scope_swap_rejected',lambda b:b.update(scope='official_test'))
    rejected('manifest_hash_swap_rejected',lambda b:b.update(manifest_sha256='0'*64))
    rejected('config_swap_rejected',lambda b:b['config'].update(alpha=.2))
    for branch in ('X','V','S','C'):
        rejected(branch+'_source_swap_rejected',lambda b,k=branch:b['input_pins']['fake-0'].update({k:'0'*64}))
    for pin in sorted(RUNTIME_PINS):
        rejected(pin+'_swap_rejected',lambda b,k=pin:b['runtime'].update({k:'0'*64}))
    rejected('support_swap_rejected',lambda b:b['runtime'].update(support_frames=8192))
    rejected('missing_metric_rejected',lambda b:b['scores']['S']['fake-0'].pop('pq'))
    rejected('score_value_swap_rejected',lambda b:b['scores']['S']['fake-0'].update(pq=9.))
    rejected('audio_swap_rejected',lambda b:b['receipts']['S']['fake-0']['render'].update(pcm_sha256='0'*64))
    rejected('clean_reference_swap_rejected',lambda b:b['receipts']['S']['fake-0']['metric'].update(clean_input_sha256='0'*64))
    rejected('missing_branch_rejected',lambda b:b['receipts'].pop('B1-C'))
    identity,identity_args=fixture(alpha=0)
    check('alpha0_reuses_S',validate_bundle(identity,**identity_args)[0]['B1-0']==identity['scores']['S'])
    try:validate_bundle(bundle,**dict(args,scope='official_val'));ok=False
    except RuntimeError:ok=True
    check('real_scope_disconnected',ok)
    result=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',
        total=len(checks),passed=sum(c['passed'] for c in checks),checks=checks,
        real_trials=0,new_scores=0,actual_waveform_or_evaluator_execution_verified=False)
    put(dest/'result.json',result);put(dest/'synthetic-binding.json',receipt)
    record(ctx,'v16_b1_score_cache_controls',[dest/'intent.json',dest/'result.json',dest/'synthetic-binding.json'],status=result['status'],split='synthetic')
    print(json.dumps({k:v for k,v in result.items() if k!='checks'}));assert result['status']=='PASS'


if __name__=='__main__':main()
