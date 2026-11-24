"""All64 descriptions and source-bootstrap confirmatory56 scalar evidence."""
import json,math,time
from pathlib import Path
from pilot_aggregate import main as descriptive,sha,dump
from pilot_contract import interval
from heldout_plan import scale_plan


def main(spec):
    assert Path('/kaggle/input').exists()
    plan=scale_plan(spec['cohort'],spec['pilot_gate'],0)
    ids=spec['cohort']['source_ids'];confirm=plan['confirmation_source_ids']
    assert ids==spec['analysis_source_ids'] and confirm==spec['source_ids'] and len(confirm)==56
    started=time.perf_counter();out=Path('heldout-scalars');out.mkdir()
    selected,baseline=plan['chosen'],plan['baseline'];views=[];primary=None;bindings=set()
    for support,parts in spec['parts_by_support'].items():
        rows={};seen=set();arm_sets=[]
        for pin in parts:
            hits=[p for p in Path('/kaggle/input').rglob(pin['result_path']) if sha(p)==pin['sha256']]
            assert len(hits)==1;result=json.loads(hits[0].read_text());base=hits[0].parent
            assert result['status']=='COMPLETE_FRESH_PAIRED_SCORE_PART' and result['n_sources']==4
            assert result['cohort_sha256']==spec['cohort_sha256'] and result['support_id']==support
            assert not seen.intersection(result['source_ids']);seen.update(result['source_ids'])
            bindings.add(result['evaluator_binding']);arm_sets.append(dict(source_ids=result['source_ids'],arms=result['arms']))
            for pin_file in result['files']:assert sha(base/pin_file['path'])==pin_file['sha256']
            for path in (base/'rows').glob('*.jsonl'):
                for line in path.read_text().splitlines():
                    r=json.loads(line)
                    if r['arm'] not in [selected,baseline] or r['region'] not in ['whole',plan['target']]:continue
                    key=(r['source_id'],r['arm'],r['aligned'],r['region']);assert key not in rows;rows[key]=r
        assert seen==set(ids)
        scalar={}
        for aligned in [False,True]:
            alignment='aligned' if aligned else 'raw';scalar[alignment]={}
            for region in set(['whole',plan['target']]):
                scalar[alignment][region]={}
                for metric in ['pq','visqol','mel_ssim','kl']:
                    values=[];missing=[]
                    for sid in confirm:
                        a=rows.get((sid,selected,aligned,region),{}).get(metric)
                        b=rows.get((sid,baseline,aligned,region),{}).get(metric)
                        if a is None or b is None or not math.isfinite(a) or not math.isfinite(b):missing.append(sid)
                        else:values.append(a-b)
                    scalar[alignment][region][metric]=dict(**interval(values),source_ids=confirm,
                        missing_sources=missing,region=region,metric=metric,contrast=selected+'-'+baseline,
                        aligned=aligned,bootstrap_draws=10000,seed=20261117,unit='source',support_id=support)
        dump(out/(support+'-confirmatory-scalars.json'),scalar)
        local=dict(spec,parts=parts,arms=['C','X',selected,baseline],primary_arm=selected,baseline_arm=baseline,
            contrasts=[[selected,baseline]],output_root=str(out/support/'all64'),
            decision_override=dict(next_action='AWAIT_HELDOUT56_PINNED_FAD',confirmatory_WIN=False))
        descriptive(local)
        p=out/support/'all64/result.json'
        views.append(dict(support_id=support,result_path=str(p.relative_to(out)),sha256=sha(p),
            alignment_arm_sets=arm_sets,aligned_limitation='Pilot intersection includes all pilot variants; new48 intersection uses the frozen pair; raw decides'))
        if support==plan['decision_support']:primary=scalar
    assert len(bindings)==1 and primary is not None
    dump(out/'primary-scalars.json',primary)
    runtime=spec['inference_runtime'];rr={r['source_id']:r for r in runtime['rows']};assert set(rr)==set(ids)
    report=dict(per_arm={arm:interval([rr[sid]['arms'][arm] for sid in confirm]) for arm in [selected,baseline]},
        contrast=dict(seconds=interval([rr[sid]['arms'][selected]-rr[sid]['arms'][baseline] for sid in confirm]),
            relative_delta=interval([rr[sid]['arms'][selected]/rr[sid]['arms'][baseline]-1 for sid in confirm])),
        model_load_s_by_worker=runtime['model_load_s_by_worker'],worker_wall_s_by_job=runtime['worker_wall_s_by_job'],
        n_sources=56,source_ids=confirm,selection8_excluded=True,
        scope='Same recorded pilot/scale inference pipeline, including full pass1 for K6 self-reference; setup listed separately')
    dump(out/'inference-runtime.json',report)
    dump(out/'result.json',dict(status='COMPLETE_HELDOUT_SCALAR_EVIDENCE',item=spec['item'],
        cohort_sha256=spec['cohort_sha256'],pilot_gate_sha256=spec['pilot_gate_sha256'],
        chosen=selected,baseline=baseline,target=plan['target'],decision_support=plan['decision_support'],
        n_sources=56,source_ids=confirm,all_source_ids=ids,selection_source_ids=plan['selection_source_ids'],
        evaluator_binding=next(iter(bindings)),views=views,bootstrap_draws=10000,seed=20261117,
        official_split='train',fresh_test_accessed=False,confirmatory_WIN=False,
        wall_s=time.perf_counter()-started,gpu_h=0,
        files=[dict(path=str(p.relative_to(out)),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(out.rglob('*')) if p.is_file()]))
