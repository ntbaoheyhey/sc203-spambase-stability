"""Merge available private component results on Kaggle and refresh the public-facing CSVs."""
import json
import math
import sys
from pathlib import Path


def main(spec,out):
    source_root=Path.cwd()/'c3_analysis'
    source_root.mkdir(exist_ok=True);sys.path.insert(0,str(source_root))
    for name,code in spec.pop('analysis_files').items():
        if Path(name).name!=name or not name.endswith('.py'):raise ValueError('Unexpected module name')
        (source_root/name).write_text(code)
    from devfit32_tables_v34 import main as tables
    from e0_focus_v34 import main as e0
    from devfit32_fad_v34 import summarize as fad
    from fad_cutoff_diagnostic import point
    from matched_power_v34 import main as power
    from type_margin_v34 import main as margins
    repeat_values = {}
    members=spec['rows'];scores={(k,a):v for k,a,v in spec['data']};embeddings={}
    for ref in spec['batches']:
        slug=ref.split('/')[1]
        root=Path.cwd().parent/'input'
        matches=[p for p in root.rglob('batch_v34/scores.jsonl') if slug in p.parts]
        if len(matches)!=1:raise ValueError('Missing or ambiguous batch '+ref)
        status_path=matches[0].parent/'result.json'
        status=json.loads(status_path.read_text()) if status_path.is_file() else {}
        seen=set()
        if status:
            assert status['split_lock']==spec['lock'] and status['status'] in ('COMPLETE','PARTIAL')
        plan_id=status.get('plan_id')
        with matches[0].open() as f:
            for line in f:
                r=json.loads(line);k=r['row_id'];a=r['arm'];component=r['component']
                if plan_id is None:plan_id=r['plan_id']
                assert k in members and r['source_id']==members[k]['source_id'] and r['plan_id']==plan_id
                if (k,a,component) in seen:raise ValueError('Duplicate component within batch')
                seen.add((k,a,component))
                for metric,val in r['values'].items():
                    if val is None:continue
                    if a == 'C3_REPEAT_S':
                        if metric in ('mel_ssim','mmsnr','kl','lsd','pq'):
                            repeat_values[k,metric] = val
                        continue
                    if metric=='clap':
                        assert len(val)==512 and all(map(math.isfinite,val));embeddings[k,a]=val
                    else:
                        assert math.isfinite(val);scores.setdefault((k,a),{}).setdefault(metric,val)
        if status.get('status')=='COMPLETE':
            assert len(seen)==status['complete']==status['requested']
        else:
            print('Partial batch',ref,len(seen),'persisted components',flush=True)
    spec['data']=[[k,a,v] for (k,a),v in scores.items()]
    tables(spec,out)
    e0(spec,out)
    power(spec,out)
    margins(spec,out)
    if repeat_values:
        from devfit32_tables_v34 import stats, write_csv
        from collections import defaultdict
        noise_rows = []
        for metric in ('mel_ssim','mmsnr','kl','lsd','pq'):
            paired = defaultdict(list)
            for (key, name), val in repeat_values.items():
                original = scores.get((key,'S'),{}).get(metric)
                if name == metric and original is not None:
                    paired[members[key]['source_id']].append(val-original)
            out_row = stats(paired)
            diffs = [v for group in paired.values() for v in group]
            noise_rows.append(dict(metric=metric,**out_row,
                                   max_abs=max(map(abs,diffs)) if diffs else None,
                                   identical=sum(v==0 for v in diffs)))
        write_csv(out/'repeat_noise_32.csv',noise_rows)
    if spec.get('run_e3'):
        from e3_comparisons_v34 import summarize as observed_e3
        observed_e3(spec,out)
    if spec.get('run_fad'):
        fad(embeddings,members,out,point)
    if spec.get('run_joint_power'):
        from joint_power_v34 import summarize as joint_power
        joint_power(spec,embeddings,out)
