"""Aggregate original private VAL score records. Only technical status is collected by default."""
import json
from pathlib import Path
import sys


def mounted(root, ref, relative):
    path = Path(relative)
    if path.is_absolute() or '..' in path.parts:
        raise ValueError('Expected a relative private result path')
    slug = ref.split('/')[1]
    hits = [p for p in root.rglob(relative) if slug in p.parts and p.is_file()]
    if len(hits)!=1:
        raise ValueError(f'Expected one {relative} for {ref}')
    return hits[0]


def read_records(path):
    with path.open() as stream:
        return [json.loads(line) for line in stream if line.strip()]


def analyse(spec, root, out):
    from sonic_val_tables_v35 import MODELS, write_registered_tables
    measured = dict(localisation=[], mixture=[], vocal=[])
    reasons = {}
    for source in spec['streams']:
        kind, ref, relative = source['kind'],source['ref'],source['path']
        stream = mounted(root,ref,relative)
        measured[kind].extend(read_records(stream))
        if kind=='localisation':
            status = json.loads(stream.with_name('status.json').read_bytes())
            if (status['ref']!=ref or status['role']!='held_out_for_design' or status['scoring_support']!=[0,1320960]
                    or status['roster_sha256']!=spec['roster_sha256'] or status['reference']!='z(C)'):
                raise ValueError('Localisation status refers to another VAL run')
            for key,message in status['missing_rows'].items():
                for model in MODELS:
                    reasons[key,model] = message
            for packed,message in status['errors'].items():
                key,model = packed.split('|')
                reasons[key,model] = message
    present = {(r['row_id'],r['separator']) for r in measured['localisation']}
    sources = {r['row_id']:r['source_id'] for r in spec['roster']}
    for (key,model),reason in reasons.items():
        if (key,model) not in present:
            measured['localisation'].append(dict(row_id=key,source_id=sources[key],separator=model,reference='z(C)',reason=reason))
    batches = []
    for batch in spec['native_x']:
        batches.append(dict(cache_dir=mounted(root,batch['cache'],'val_native_scores/status.json').parent,
                            stage_path=mounted(root,batch['stage'],'val_eval_stage/manifest.json'),
                            shared_path=mounted(root,batch['shared'],'val_eval_pr5/manifest.json'),
                            blend_paths=[mounted(root,ref,'c4-val-blend/manifest.json') for ref in batch['blends']]))
    tables = write_registered_tables(out,spec['roster'],**measured,native_x_batches=batches,
                                    credits=spec['credits'],analyses=spec['analyses'],
                                    draws=spec['draws'],seed=spec['seed'])
    status = dict(status='COMPLETE',role='held_out_for_design',ref=spec['ref'],roster_sha256=spec['roster_sha256'],
                  credit_sha256=spec['credit_sha256'],summary_rows={k:len(v) for k,v in tables.items()},
                  inputs=spec['streams'],native_x=spec['native_x'])
    (out/'status.json').write_text(json.dumps(status,indent=2,allow_nan=False)+'\n')


def main(spec, out):
    cwd = Path.cwd()
    root = cwd.parent/'input'
    if cwd.name!='working' or cwd.parent.name!='kaggle' or not root.is_dir():
        raise RuntimeError('Real VAL summary computation requires private Kaggle')
    for name,source in spec.pop('files').items():
        if Path(name).name!=name:
            raise ValueError('Unexpected table runtime path')
        Path(name).write_text(source)
    sys.path.insert(0,str(Path.cwd()))
    analyse(spec,root,out)
