"""Submit the registered VAL tables on private Kaggle using the original measurement streams."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

from guard_c3 import guard,lease_record
from kaggle_v34 import collect,program,submit
from run_sonic_eval_v35 import EVALUATION_SHA, OUT, PIN
from sonic_val_population_v35 import git

CREDITS_PIN = '3071e92aef64bd68f770500e9b8f0cb7c04cd16e'
CREDITS_SHA = '7612e04ebb65b3f2c30264a5acc4891fb2832a4044d29c3af510bbacce3df63e'
WORKER = Path('src/lanes/c3/sonic_val_private_tables_v35.py')
C1_186_PIN = '541cd94dc9a4ac648ef8da477e4a5c164ccd1180'
sys.path.insert(0,str(WORKER.resolve().parent))
from sonic_val_eligibility_v35 import ANALYSIS_SHA, AnalysisPopulation


def analysis_registration():
    original = git('show',PIN+':docs/v35/sonic_val/evaluation.jsonl')
    effective = git('show',C1_186_PIN+':docs/v35/sonic_val/evaluation_c1_186.jsonl')
    if (hashlib.sha256(original).hexdigest()!=EVALUATION_SHA
            or hashlib.sha256(effective).hexdigest()!=ANALYSIS_SHA):
        raise ValueError('Unexpected execution or effective analysis manifest')
    lines = original.splitlines(keepends=True)
    fields = ('row_id','source_id','design_role','inner_split','focus_union','focus_fault','vocal_label')
    roster = [{k:r[k] for k in fields} for r in map(json.loads,lines)]
    ids = [json.loads(line)['row_id'] for line in effective.splitlines()]
    population = AnalysisPopulation(roster,ids)
    if b''.join(line for row,line in zip(roster,lines) if row['row_id'] in population.ids)!=effective:
        raise ValueError('C1-186 changed an execution row or its order')
    return roster, ids


def registered_credits():
    raw = git('show',CREDITS_PIN+':docs/v35/sonic_val/artist_credits.csv')
    if hashlib.sha256(raw).hexdigest()!=CREDITS_SHA:
        raise ValueError('Registered C1-178 credit mapping differs')
    return {r['source_id']:dict(credited_artist=r['credited_artist'],reason=r['reason'])
            for r in csv.DictReader(io.StringIO(raw.decode())) if r['role']=='held_out_for_design'}


def streams_for(kind, arguments):
    streams = []
    for arg in arguments:
        if kind=='localisation':
            ref,path = arg,'val_localisation/records.jsonl'
        else:
            ref,sep,path = arg.partition('::')
            if not sep or Path(path).is_absolute() or '..' in Path(path).parts or not path.endswith('.jsonl'):
                raise ValueError('Supply a versioned score ref::path/to/records.jsonl')
        owner,slug = ref.split('/')
        guard(owner,ref)
        if not slug.startswith('sc203-c3-v34-val-') or 'selector' in slug:
            raise ValueError('Only held-out VAL measurements enter evaluation tables')
        streams.append(dict(kind=kind,ref=ref,path=path))
    return streams


def specification(args):
    streams = [s for k in ('localisation','mixture','vocal') for s in streams_for(k,getattr(args,k))]
    analyses = []
    if args.localisation:
        analyses.extend(['localisation','floor'])
    if args.mixture:
        analyses.append('mixture')
        if args.vocal:
            analyses.append('vocal')
    if not analyses or (args.vocal or args.native_x) and not args.mixture:
        raise ValueError('Expected original scores for a four-version or matched-PQ analysis')
    refs = {s['ref'] for s in streams}
    batches = []
    for descriptor in args.native_x:
        batch = json.loads(descriptor.read_bytes())
        for k,prefix in [('cache','native-x'),('stage','eval-stage'),('shared','eval-pr5')]:
            ref=batch[k];owner,slug=ref.split('/')
            guard(owner,ref)
            if not slug.startswith('sc203-c3-v34-val-'+prefix+'-'):
                raise ValueError('Unexpected C1-174 input or output locator')
        if not batch['blends']:
            raise ValueError('Expected released C4 X aliases')
        for ref in batch['blends']:
            owner,slug = ref.split('/')
            if owner not in lease_record()['leases']['C4'] or not slug.startswith('sc203-c4-v35-'):
                raise ValueError('Expected the private C4 evaluation comparator')
        refs.update([batch['cache'],batch['stage'],batch['shared'],*batch['blends']])
        batches.append(batch)
    roster, eligible = analysis_registration()
    modules = ('sonic_val_tables_v35','ext_summary_v35','sonic_val_precision_v35','sonic_native_cache_v35',
               'sonic_val_eligibility_v35')
    files = {m+'.py':(WORKER.parent/(m+'.py')).read_text() for m in modules}
    return dict(ref=args.owner+'/'+args.name,streams=streams,native_x=batches,roster=roster,
                analysis_row_ids=eligible,analysis_manifest_sha256=ANALYSIS_SHA,
                roster_sha256=EVALUATION_SHA,credits=registered_credits(),credit_sha256=CREDITS_SHA,
                analyses=analyses,draws=10000,seed=20261120,files=files),sorted(refs)


def collect_analysis(owner, name, *, tables=False):
    target=OUT/name
    _,fetched=collect(owner,name,{'status.json'},'val_tables',target)
    if 'status.json' not in fetched:
        return
    status=json.loads((target/'status.json').read_bytes())
    if (status['ref']!=owner+'/'+name or status.get('execution_manifest_sha256')!=EVALUATION_SHA
            or status.get('analysis_manifest_sha256')!=ANALYSIS_SHA):
        raise ValueError('VAL table output belongs to a different analysis release')
    names={key+'.csv' for key,n in status['summary_rows'].items() if n and (tables or key=='coverage')}
    if names:
        collect(owner,name,names,'val_tables',target)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=('submit','collect'))
    cli.add_argument('owner');cli.add_argument('name')
    cli.add_argument('--localisation',action='append',default=[],help='C3 private localisation ref')
    for name in ('mixture','vocal'):
        cli.add_argument('--'+name,action='append',default=[],help='C3 ref::relative normalized scalar JSONL path')
    cli.add_argument('--native-x',type=Path,action='append',default=[],help='JSON object with cache, stage, shared and blends refs')
    cli.add_argument('--tables',action='store_true',help='Collect results after C1 has recorded the selector decision')
    args=cli.parse_args()
    guard(args.owner,args.owner+'/'+args.name)
    if not args.name.startswith('sc203-c3-v34-val-tables-'):
        cli.error('Expected a VAL evaluation tables job')
    if args.action=='submit':
        spec,refs=specification(args)
        submit(args.owner,args.name,program(WORKER,spec,'val_tables'),kernels=refs,timeout=7200)
    else:
        collect_analysis(args.owner,args.name,tables=args.tables)
