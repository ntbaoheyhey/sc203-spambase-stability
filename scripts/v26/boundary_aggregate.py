"""K2/K3 pilot decisions use only the preregistered support and held-out half."""
import json
from pathlib import Path
import subprocess
import sys
import time
from pilot_aggregate import main as aggregate_view,sha,dump
from boundary_contract import boundary_decision


def main(spec):
    assert Path('/kaggle/input').exists() and spec['item'] in ['k2','k3']
    subprocess.run([sys.executable,'-m','unittest','test_boundary_score','-v'],check=True)
    start=time.perf_counter()
    decision_support='common' if spec['item']=='k2' else 'full'
    rows={};seen=set();features={}
    for pin in spec['parts_by_support'][decision_support]:
        hits=[p for p in Path('/kaggle/input').rglob(pin['result_path']) if sha(p)==pin['sha256']]
        assert len(hits)==1
        base=hits[0].parent;r=json.loads(hits[0].read_text())
        assert r['cohort_sha256']==spec['cohort_sha256'] and r['support_id']==decision_support
        assert r['n_sources']==4 and not seen.intersection(r['source_ids']);seen.update(r['source_ids'])
        for pin in r['files']:assert sha(base/pin['path'])==pin['sha256']
        for p in (base/'rows').glob('*.jsonl'):
            for line in p.read_text().splitlines():
                row=json.loads(line);key=(row['source_id'],row['arm'],row['aligned'],row['region'])
                assert key not in rows;rows[key]=row
        if spec['item']=='k2':
            for line in (base/'diagnostics/e3-e5.jsonl').read_text().splitlines():
                row=json.loads(line);key=(row['source_id'],row['arm'])
                assert key not in features;features[key]=row
    assert seen==set(spec['cohort']['pilot_source_ids'])
    decision=boundary_decision(rows,spec['cohort']['pilot_source_ids'],spec['item'])
    primary=decision['chosen_on_selection'] or ('peak' if spec['item']=='k2' else 'Z646')
    views=[]
    for support,parts in spec['parts_by_support'].items():
        out='boundary-aggregate/'+support
        aggregate_view(dict(spec,parts=parts,primary_arm=primary,output_root=out,decision_override=decision))
        p=Path(out)/'result.json'
        views.append(dict(support_id=support,result_path=support+'/result.json',sha256=sha(p),
                          decision_support=support==decision_support))
    root=Path('boundary-aggregate')
    dump(root/'pilot-decision.json',decision)
    if spec['item']=='k2':
        # Source/group/domain summaries and carry comparisons remain descriptive.
        import numpy as np
        from pilot_contract import interval
        from collections import defaultdict
        buckets=defaultdict(list)
        records=spec['decoder_ranges']
        for row in records:
            for arm,traces in row['arms'].items():
                for trace in traces:
                    for region,stats in trace['raw'].items():
                        for label in ['all','domain:'+row['domain'],'group:'+row['group']]:
                            buckets[arm,trace['chunk'],region,label].append(dict(source_id=row['source_id'],**stats))
        summaries=[]
        for (arm,chunk,region,label),values in sorted(buckets.items()):
            assert len({r['source_id'] for r in values})==len(values)
            summaries.append(dict(arm=arm,chunk=chunk,region=region,grouping=label,
                over_range_fraction=interval([r['over_range']/r['samples'] for r in values]),
                peak=interval([r['peak'] for r in values]),
                excess_mean_square=interval([r['excess_squared_sum']/r['samples'] for r in values])))
        dump(root/'raw-decoder-ranges.json',dict(summaries=summaries,source_records=records,
            status='DESCRIPTIVE_NOT_A_VALIDATED_ARTIFACT_LABEL'))
        from scipy.stats import spearmanr
        correlations=[]
        for (arm,chunk,region,label),values in sorted(buckets.items()):
            if label!='all':continue
            for code in ['E3','E5']:
                valid=[];missing=[]
                for row in values:
                    feature=features.get((row['source_id'],arm),{}).get('features',{}).get(code,{})
                    if feature.get('available') and feature.get('score') is not None:
                        valid.append((row['over_range']/row['samples'],feature['score']))
                    else:missing.append(row['source_id'])
                a=np.asarray(valid,dtype=float)
                available=len(a)>=3 and np.std(a[:,0])>0 and np.std(a[:,1])>0
                correlations.append(dict(arm=arm,chunk=chunk,region=region,feature=code,n_sources=len(valid),missing_sources=missing,
                    pearson=float(np.corrcoef(a.T)[0,1]) if available else None,
                    spearman=float(spearmanr(a[:,0],a[:,1]).statistic) if available else None,
                    reason=None if available else 'fewer_than_3_or_zero_variance',
                    interpretation='Descriptive only; raw decoder over-range vs whole-common-output feature; no causal or validated-label claim'))
        dump(root/'over-range-feature-correlation.json',dict(correlations=correlations,
            feature_records=list(features.values()),p_values_computed=False))
    result=dict(status='COMPLETE_BOUNDARY_PILOT_AGGREGATE',item=spec['item'],n_sources=16,
                cohort_sha256=spec['cohort_sha256'],decision=decision,next_action=decision['next_action'],
                verdict='KILL' if decision['next_action']=='KILL' else 'INCONCLUSIVE',
                common_diagnostics=spec.get('common_diagnostics'),
                views=views,wall_s=time.perf_counter()-start,gpu_h=0,official_split='train',
                files=[dict(path=str(p.relative_to(root)),sha256=sha(p),bytes=p.stat().st_size)
                       for p in sorted(root.rglob('*')) if p.is_file()])
    dump(root/'result.json',result)
