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
    members=spec['rows'];scores={(k,a):v for k,a,v in spec['data']};embeddings={}
    for ref in spec['batches']:
        slug=ref.split('/')[1]
        root=Path.cwd().parent/'input'
        matches=[p for p in root.rglob('batch_v34/scores.jsonl') if slug in p.parts]
        if len(matches)!=1:raise ValueError('Missing or ambiguous batch '+ref)
        status=json.loads((matches[0].parent/'result.json').read_text());seen=set()
        assert status['split_lock']==spec['lock'] and status['status'] in ('COMPLETE','PARTIAL')
        with matches[0].open() as f:
            for line in f:
                r=json.loads(line);k=r['row_id'];a=r['arm'];component=r['component']
                assert k in members and r['source_id']==members[k]['source_id'] and r['plan_id']==status['plan_id']
                if (k,a,component) in seen:raise ValueError('Duplicate component within batch')
                seen.add((k,a,component))
                for metric,val in r['values'].items():
                    if val is None:continue
                    if metric=='clap':
                        assert len(val)==512 and all(map(math.isfinite,val));embeddings[k,a]=val
                    else:
                        assert math.isfinite(val);scores.setdefault((k,a),{}).setdefault(metric,val)
        assert len(seen)==status['complete']
    spec['data']=[[k,a,v] for (k,a),v in scores.items()]
    tables(spec,out);e0(spec,out)
    if spec.get('run_fad'):
        fad(embeddings,members,out,point)
