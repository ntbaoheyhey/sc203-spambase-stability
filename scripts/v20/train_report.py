"""Development-only locked-criterion tables from sealed Kaggle records."""
import json
from pathlib import Path
import numpy as np
import s2_lite as stats
from dev_analysis import check_records, gate
from metric_runtime import write, sha


def main(spec):
    rows=[]
    for p in Path('/kaggle/input').rglob('learned-dev/result.json'):
        value=json.loads(p.read_text())
        if len(value.get('rows',[]))==168:rows=value['rows']
    check_records(rows,[r['id'] for r in spec['rows']])
    assert len({r['source_id'] for r in rows})==24
    branches=('input','vae','sonicmaster','B1-0','B1-C','Cstar','blend_0p5','vrg_residual_1','M1')
    methods=('B1-0','B1-C','Cstar','M1')
    metadata=[];scores=[];vectors=[]
    for row in rows:
        sid=row['sample_id'];attrs=row['attributes']
        assert 1<=len(attrs)<=3
        metadata.append(dict(sample_id=sid,source_id=row['source_id'],attributes=attrs,
            group={1:'Single',2:'Double',3:'Triple'}[len(attrs)]))
        for branch in branches:
            for metric in stats.SCALARS+tuple(attrs):
                scores.append(dict(sample_id=sid,branch=branch,metric=metric,value=row['scores'][branch][metric]))
        for branch,embedding in row['embeddings'].items():
            vectors.append(dict(sample_id=sid,branch=branch,embedding=embedding))
    arrays,embeddings=stats.validate(metadata,scores,vectors,branches)
    denominators={attr:max(1e-6,float(np.nanmean(arrays['input',attr]))) for attr in stats.ATTRS}
    out=Path('train-report');out.mkdir(exist_ok=False)
    groups=[]
    for group in stats.GROUPS:
        mask=stats.select(metadata,group)
        selected=[r for r,m in zip(metadata,mask) if m]
        assert selected
        result=stats.analyze_group(selected,{k:v[mask] for k,v in arrays.items()},
            {k:v[mask] for k,v in embeddings.items()},methods,branches,group=group,
            denominators=denominators,fad_bootstrap=True)
        write(out/(group.replace(':','-')+'.json'),result);groups.append(result)
        print(json.dumps(dict(group=group,completed=len(groups),expected=23)),flush=True)
    result=stats.assemble(groups,methods)
    result.update(scientific_label='TRAIN_DEV1_EXPLORATORY_ONLY',official_test_analysis=False,
        source_count=24,sample_count=168,g2=gate(rows,learned=True),
        oracle_C=dict(status='NA',reason='Manifests contain prompt labels but no true EQ parameter values'),
        denominators=denominators,denominator_scope='dev-1 only, X target error floor 1e-6',
        fad_numerics='Complete-span covariance method; original baseline discrepancy retained, no official-test inference',
        rms_and_secondary={b:dict(rms=float(np.mean([r['scores'][b]['rms'] for r in rows])),
            secondary_dynamics_db_std=float(np.mean([r['scores'][b]['secondary_dynamics_db_std'] for r in rows
                if r['scores'][b]['secondary_dynamics_db_std'] is not None]))) for b in branches})
    write(out/'result.json',result)
