"""Metadata and existing timing receipts only; no new audio/scoring/trial."""
from common import *
from target_guard import ATTRIBUTES


def coverage(rows):
    output={}
    for attr in ATTRIBUTES:
        matched=[r for r in rows if r['specifics']==[attr]]
        n=len(matched);sources=len({r['source_id'] for r in matched})
        output[attr]=dict(samples=n,sources=sources,route_eligible=n>=10 and sources>=5)
    return output


def main():
    ctx=launch('selection-coverage-cost-audit',__file__,parameters=dict(metadata_only=True,
        no_audio_read=True,real_trials=0,new_metric_calls=0,existing_pq_timing_extrapolation_only=True))
    dest=OUT/'selection-coverage-cost-audit';dest.mkdir()
    source=OUT/'selection-folds-prospective/folds.json';data=read(source);rows=data['rows']
    assert len(rows)==64 and all(r['official_split']=='val' for r in rows)
    timing_result=OUT/'pq-baseline-audit-v2/result.json'
    records=[read(p) for p in (OUT/'pq-baseline-audit-v2').glob('*_deg*-*.json')]
    assert len(records)==150
    put(dest/'intent.json',dict(utc=now(),parameters=ctx['parameters'],inputs=[artifact(source),artifact(timing_result)]))
    full=coverage(rows);outer=[];inner=[]
    for fold in data['folds']:
        fit=[r for r in rows if r['source_id'] in set(fold['fitting_sources'])]
        outer.append(dict(fold=fold['outer_fold'],coverage=coverage(fit)))
        for i,part in enumerate(fold['inner_partitions']):
            fit_inner=[r for r in rows if r['source_id'] in set(part['fitting_sources'])]
            inner.append(dict(outer_fold=fold['outer_fold'],inner_fold=i,coverage=coverage(fit_inner)))
    summary=[]
    for a in ATTRIBUTES:
        counts=[r['coverage'][a]['samples'] for r in inner]
        summary.append(dict(attribute=a,full=full[a],
            eligible_outer_fits=sum(r['coverage'][a]['route_eligible'] for r in outer),
            eligible_inner_fits=sum(r['coverage'][a]['route_eligible'] for r in inner),
            inner_sample_min=min(counts),inner_sample_max=max(counts)))
    # Audit did two different preprocessing paths per pair, plus four repeat/file
    # controls. This is an amortized mixed-workload estimate, not a direct-only benchmark.
    calls=2*len(records)+4
    mean_equivalent=read(timing_result)['wall_s']/calls
    inner_candidates=sum(len(f['fitting_sources'])*f['trials_maximum']*2 for f in data['folds'])
    candidate_union=150*64*2
    workloads=[('fixed_test_six_new_branches',6*1400),
        ('fixed_test_with_three_comparison_baselines',9*1400),
        ('selection_candidates_with_per_sample_reuse',candidate_union),
        ('selection_candidates_without_inner_to_final_reuse',inner_candidates+candidate_union)]
    estimates=[dict(workload=name,predictor_calls=count,
        illustrative_pq_hours=count*mean_equivalent/3600) for name,count in workloads]
    result=dict(utc=now(),status='PASS_METADATA_AND_TIMING_ANALYSIS',coverage=summary,
        eligible_labels_in_any_inner_fit=[r['attribute'] for r in summary if r['eligible_inner_fits']],
        absent_labels=[r['attribute'] for r in summary if r['full']['samples']==0],
        pq_audit_calls=calls,pq_audit_wall_s=read(timing_result)['wall_s'],
        mixed_workload_amortized_s_per_call=mean_equivalent,estimates=estimates,
        estimates_include_transform_attributes_CLAP_STFT_CI=False,
        estimates_are_new_workload_measurements=False,new_real_trials=0,new_metric_calls=0,
        additional_gpu_authorized=False)
    put(dest/'partitions.json',dict(full=full,outer=outer,inner=inner));put(dest/'result.json',result)
    lines=['# Validation routing coverage and compute planning','',
        'This analysis reads only the committed 64-source fold metadata and existing PQ timing receipts. It generates no audio, scores or real trials and changes no selection rule.','',
        'Only the `comp` label meets the existing minimum of ten fitting samples from five sources in any inner fit. Every other label routes to S under the prospective B1-route rule. This is a count/coverage result, not a selected route or evidence of an improvement. Fixed B1-0/B1-C selection can still use the available samples, with the same narrow EQ/Dynamics generalization limit.','',
        '| Label | Full samples/sources | Eligible outer fits /5 | Eligible inner fits /20 | Inner sample range |',
        '|---|---:|---:|---:|---:|']
    for r in summary:
        lines.append(f"| {r['attribute']} | {r['full']['samples']}/{r['full']['sources']} | {r['eligible_outer_fits']} | {r['eligible_inner_fits']} | {r['inner_sample_min']}–{r['inner_sample_max']} |")
    lines+=['','The source folds remain fixed. No label threshold is lowered, and official-test sources cannot fill a missing validation group. The completed WS4 run retains its full 1.0 T4-hour reservation; this analysis authorizes no additional launch.','',
        'The existing CPU PQ audit took 287.19 s for 304 predictor calls, including two different preprocessing paths, I/O and repeat controls: about 0.945 s per call amortized. It used two CPU threads on this Mac. The following are linear planning estimates from that mixed workload, not new direct-path benchmarks or completion promises.','',
        '| Workload | PQ calls | Illustrative PQ-only hours |','|---|---:|---:|']
    for row in estimates:lines.append(f"| {row['workload']} | {row['predictor_calls']} | {row['illustrative_pq_hours']:.2f} |")
    lines+=['','These estimates exclude STFT/rendering, scalar/attribute metrics, CLAP/FAD, source bootstrap, cache checks and shared-machine contention. They assume one persistent predictor and do not establish the total campaign duration. Candidate counts conservatively render both transfer variants for all 150 configurations and all 64 validation samples; an exact identity or duplicate cache may save work.','',
        'Per-sample reuse across inner, outer and final validation stages matters: the same transform/input/runtime/PCM recipe must reuse its existing score even though the enclosing fold manifest changes. Otherwise final comparison repeats most expensive evaluations. Reuse is permitted only with verified execution provenance; consistent self-reported hashes alone are insufficient. Failed trials remain in the original budget even when their already-sampled configurations participate in the separately recorded final fixed-union comparison.','',
        'No full-run timing or real WS5 efficacy is claimed. The original gates remain closed. Evidence: `outputs/v16_20261108T162135Z/selection-coverage-cost-audit/{intent,partitions,result}.json`.']
    assert result['eligible_labels_in_any_inner_fit']==['comp']
    (DOCS/'WS5_COVERAGE_AND_COST.md').write_text('\n'.join(lines)+'\n')
    record(ctx,'v16_selection_coverage_cost_audit',[dest/'intent.json',dest/'partitions.json',dest/'result.json',DOCS/'WS5_COVERAGE_AND_COST.md'],status=result['status'],split='official_val_metadata')
    print(json.dumps({k:v for k,v in result.items() if k not in ('coverage',)}))


if __name__=='__main__':main()
