"""Submit the registered VAL tables on private Kaggle using the original measurement streams."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys

from guard_c3 import guard,lease_record
from kaggle_v34 import collect,program,submit
from run_sonic_eval_v35 import EVALUATION_SHA, OUT, PIN, SHARDS, stage_spec
from sonic_val_population_v35 import git

CREDITS_PIN = '3071e92aef64bd68f770500e9b8f0cb7c04cd16e'
CREDITS_SHA = '7612e04ebb65b3f2c30264a5acc4891fb2832a4044d29c3af510bbacce3df63e'
WORKER = Path('src/lanes/c3/sonic_val_private_tables_v35.py')
ALIAS_PACK_PREFIX = 'sc203-c3-v34-val-tables-aliases-'
SCORE_PACK_PREFIX = 'sc203-c3-v34-val-tables-scores-'
C1_186_PIN = '541cd94dc9a4ac648ef8da477e4a5c164ccd1180'
sys.path.insert(0,str(WORKER.resolve().parent))
from sonic_val_eligibility_v35 import ANALYSIS_SHA, AnalysisPopulation
from sonic_val_private_tables_v35 import MIXTURE_STREAM, SCORE_FILES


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


def alias_pack_sources(paths):
    owners = set(lease_record()['leases']['C4'])
    sources = {}
    for path in paths:
        batch = json.loads(path.read_bytes())
        if batch['version'] != 1:
            raise ValueError('Expected a version-one C3 alias descriptor')
        for ref in batch['blends']:
            owner, slug = ref.split('/')
            digest = batch['metadata_sha256'][ref]
            if (owner not in owners or not slug.startswith('sc203-c4-v35-val-blend-')
                    or not re.fullmatch(r'[0-9a-f]{64}', digest) or sources.get(ref, digest) != digest):
                raise ValueError('Conflicting or invalid original C4 manifest ' + ref)
            sources[ref] = digest
    if not sources:
        raise ValueError('Expected released C4 alias manifests')
    return sources


def bind_alias_pack(path, expected, spec, refs):
    """Replace matching C4 mounts with a previously collected private pack."""
    raw = path.read_bytes()
    index = json.loads(raw)
    ref = index['ref']
    owner, slug = ref.split('/')
    guard(owner, ref)
    if not slug.startswith(ALIAS_PACK_PREFIX) or index['version'] != 1 or ref == spec['ref']:
        raise ValueError('Expected a separate private C3 alias pack at version one')
    packed = expected.keys() & index['manifest_sha256'].keys()
    if not packed or any(expected[k] != index['manifest_sha256'][k] for k in packed):
        raise ValueError('Packed C4 releases differ from the requested originals')
    refs.difference_update(packed)
    refs.add(ref)
    spec['alias_pack'] = dict(ref=ref, version=1, sha256=hashlib.sha256(raw).hexdigest())


def mixture_table_status(table_ref, root):
    owner, slug = table_ref.split('/')
    guard(owner, table_ref)
    if not slug.startswith('sc203-c3-v34-val-tables-mix-'):
        raise ValueError('A private mixture table must name the original streams')
    raw = (root / slug / 'status.json').read_bytes()
    table = json.loads(raw)
    if (table['ref'] != table_ref or table['status'] != 'COMPLETE' or table['role'] != 'held_out_for_design'
            or table['execution_manifest_sha256'] != EVALUATION_SHA or table['analysis_manifest_sha256'] != ANALYSIS_SHA):
        raise ValueError('Unexpected registered mixture table')
    return table, hashlib.sha256(raw).hexdigest()


def score_pack_spec(ref, table_ref, inspect, root=OUT):
    table, status_sha = mixture_table_status(table_ref, root)

    def private_v1(target):
        info = inspect(target)
        if not info['private'] or info['version'] != 1:
            raise ValueError(f'Expected a private version-one source for {target}')
        return info['source_sha256']
    parent = dict(ref=table_ref, version=1, status_sha256=status_sha,
                  source_sha256=private_v1(table_ref))
    sources = {}
    for stream in table['inputs']:
        source = stream['ref']
        owner, slug = source.split('/')
        guard(owner, source)
        if (stream['kind'] != 'mixture' or stream['path'] != MIXTURE_STREAM or source in sources
                or not slug.startswith('sc203-c3-v34-val-assess-mix-')):
            raise ValueError('Expected distinct original C3 mixture checkpoints')
        status = (root / slug / 'status.json').read_bytes()
        source_status = json.loads(status)
        if source_status['population']['ref'] != source or source_status['numeric_values_released'] is not False:
            raise ValueError('Technical status differs from the named checkpoint')
        sources[source] = dict(version=1, status_sha256=hashlib.sha256(status).hexdigest(),
                               source_sha256=private_v1(source))
    if not sources:
        raise ValueError('The registered table has no mixture streams')
    return dict(ref=ref, source_table=parent, score_sources=sources)


def bind_score_pack(path, spec, refs, root=OUT):
    raw = path.read_bytes()
    index = json.loads(raw)
    ref = index['ref']
    owner, slug = ref.split('/')
    guard(owner, ref)
    if not slug.startswith(SCORE_PACK_PREFIX) or ref == spec['ref'] or index['version'] != 1:
        raise ValueError('Expected a separate private C3 score pack at version one')
    parent = index['source_table']
    table, status_sha = mixture_table_status(parent['ref'], root)
    originals = {s['ref'] for s in table['inputs'] if s['kind'] == 'mixture' and s['path'] == MIXTURE_STREAM}
    if (parent['version'] != 1 or parent['status_sha256'] != status_sha or len(originals) != len(table['inputs'])
            or originals != index['sources'].keys()):
        raise ValueError('Score pack does not reproduce the source table input list')
    packed, direct = set(), set()
    for stream in spec['streams']:
        source = stream['ref']
        entry = index['sources'].get(source)
        if entry is None or stream['kind'] != 'mixture' or stream['path'] != MIXTURE_STREAM:
            direct.add(source)
            continue
        status = (root / source.split('/')[1] / 'status.json').read_bytes()
        if (entry['version'] != 1 or entry['status_sha256'] != hashlib.sha256(status).hexdigest()
                or not re.fullmatch('[0-9a-f]{64}', entry['source_sha256'])
                or set(entry['files']) != set(SCORE_FILES)
                or any(not re.fullmatch('[0-9a-f]{64}', h) for h in entry['files'].values())):
            raise ValueError(f'Score pack differs from the named original for {source}')
        packed.add(source)
    if not packed:
        raise ValueError('No requested mixture streams are present in the score pack')
    refs.difference_update(packed - direct)
    refs.add(ref)
    spec['score_pack'] = dict(ref=ref, version=1, sha256=hashlib.sha256(raw).hexdigest())


def embed_native_manifests(spec, refs, root=OUT):
    """Include the published stage and PR5 metadata without mounting their audio outputs."""
    manifests = {}
    for batch in spec['native_x']:
        for role in ('stage', 'shared'):
            ref = batch[role]
            raw = (root / ref.split('/')[1] / 'manifest.json').read_bytes()
            if (hashlib.sha256(raw).hexdigest() != batch['metadata_sha256'][ref]
                    or json.loads(raw)['ref'] != ref):
                raise ValueError(f'Native manifest differs from the published descriptor for {ref}')
            manifests[ref] = raw.decode('utf-8')
    if not manifests:
        raise ValueError('Embedding native manifests requires a native X descriptor')
    spec['native_manifest_text'] = manifests
    stream_refs = {stream['ref'] for stream in spec['streams']}
    refs.difference_update(manifests.keys() - stream_refs)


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
    spec = dict(ref=args.owner+'/'+args.name,streams=streams,native_x=batches,roster=roster,
                analysis_row_ids=eligible,analysis_manifest_sha256=ANALYSIS_SHA,
                roster_sha256=EVALUATION_SHA,credits=registered_credits(),credit_sha256=CREDITS_SHA,
                analyses=analyses,draws=10000,seed=20261120,files=files)
    if getattr(args, 'common_quartet', False):
        if not args.localisation:
            raise ValueError('Shared quartet estimates require a localisation stream')
        spec['common_quartet'] = True
    if getattr(args, 'alias_pack', None):
        bind_alias_pack(args.alias_pack, alias_pack_sources(args.native_x), spec, refs)
    if getattr(args, 'score_pack', None):
        bind_score_pack(args.score_pack, spec, refs)
    if getattr(args, 'embed_native_manifests', False):
        embed_native_manifests(spec, refs)
    return spec, sorted(refs)


def quartet_support_spec(ref, source_table):
    """Describe the frozen vocal population and bind the source membership to its v1 export."""
    source_owner, slug = source_table.split('/')
    guard(source_owner, source_table)
    if ref == source_table or not re.fullmatch(r'sc203-c3-v34-val-tables-[a-z0-9-]+', slug):
        raise ValueError('Expected a separate C3 evaluation table')
    folder = OUT / slug
    raw = (folder / 'status.json').read_bytes()
    parent = json.loads(raw)
    if (parent['ref'] != source_table or parent['status'] != 'COMPLETE' or parent['role'] != 'held_out_for_design'
            or parent['execution_manifest_sha256'] != EVALUATION_SHA or parent['analysis_manifest_sha256'] != ANALYSIS_SHA
            or parent['credit_sha256'] != CREDITS_SHA or not parent['summary_rows'].get('membership')
            or not parent['summary_rows'].get('localisation') or not parent['summary_rows'].get('floors')):
        raise ValueError('Expected the registered quartet and separator-floor table')
    registration, eligible = analysis_registration()
    eligible = set(eligible)
    vocal = {r['row_id']: r for r in registration
             if r['row_id'] in eligible and r['focus_union'] and r['vocal_label'] == 'vocal'}
    credits = registered_credits()
    roster = {}
    for shard in SHARDS:
        for row in stage_spec([shard])['rows']:
            key, sid = row['row_id'], row['source_id']
            if key in vocal:
                if key in roster or sid != vocal[key]['source_id']:
                    raise ValueError('A quartet row belongs to another track or two stage shards')
                roster[key] = dict(source_id=sid, shard=shard, credit=credits[sid]['credited_artist'],
                                   focus_fault=vocal[key]['focus_fault'])
    if roster.keys() != vocal.keys():
        raise ValueError('Stage shards do not cover the registered vocal population')
    freeze = json.loads(git('show', PIN + ':docs/v35/sonic_val/pipeline.json'))
    source = dict(ref=source_table, version=1, status_sha256=hashlib.sha256(raw).hexdigest(),
                  coverage_sha256=hashlib.sha256((folder / 'coverage.csv').read_bytes()).hexdigest())
    return dict(ref=ref, source_table=source, roster=roster, shards=SHARDS,
                models=freeze['evaluation']['measurement_separators'])


def collect_analysis(owner, name, *, tables=False):
    target=OUT/name
    _,fetched=collect(owner,name,{'status.json'},'val_tables',target)
    if 'status.json' not in fetched:
        return
    status=json.loads((target/'status.json').read_bytes())
    if (status['ref']!=owner+'/'+name or status.get('execution_manifest_sha256')!=EVALUATION_SHA
            or status.get('analysis_manifest_sha256')!=ANALYSIS_SHA):
        raise ValueError('VAL table output belongs to a different analysis release')
    allowed = {'coverage'}
    if tables:
        if status.get('common_quartet'):
            allowed.update(('common_localisation','common_floors'))
        else:
            allowed.update(('localisation','floors','matched'))
    names={key+'.csv' for key,n in status['summary_rows'].items() if n and key in allowed}
    if names:
        collect(owner,name,names,'val_tables',target)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=('submit','collect','pack-aliases','collect-aliases','quartet-support',
                                       'pack-scores','collect-score-index'))
    cli.add_argument('owner');cli.add_argument('name')
    cli.add_argument('--localisation',action='append',default=[],help='C3 private localisation ref')
    cli.add_argument('--common-quartet', action='store_true',
                     help='Also export quartet and floor estimates on shared rows with identical X/C/Cv/S waveforms')
    for name in ('mixture','vocal'):
        cli.add_argument('--'+name,action='append',default=[],help='C3 ref::relative normalized scalar JSONL path')
    cli.add_argument('--native-x',type=Path,action='append',default=[],help='JSON object with cache, stage, shared and blends refs')
    cli.add_argument('--alias-pack',type=Path,help='Reuse manifests from this collected index.json in a table or a new pack')
    cli.add_argument('--score-pack',type=Path,help='Reuse original private mixture checkpoints bound by this index.json')
    cli.add_argument('--embed-native-manifests',action='store_true',
                     help='Include exact published stage and PR5 manifest bytes in the private table package')
    cli.add_argument('--source-table',help='Completed private v1 table supplying quartet membership or mixture source refs')
    cli.add_argument('--mixture-snapshot',nargs=2,metavar=('C3_PIN','C4_PIN'),
                     help='Intersect quartet membership with all 17 finite mixture arms in a published C3/C4 snapshot')
    cli.add_argument('--tables',action='store_true',help='Collect the approved aggregate tables after release')
    args=cli.parse_args()
    if args.common_quartet and args.action != 'submit':
        cli.error('--common-quartet applies to a private table submission')
    if args.score_pack and args.action != 'submit':
        cli.error('A score pack is an input to a private table submission')
    if args.embed_native_manifests and args.action != 'submit':
        cli.error('Embedding native manifests applies to a private table submission')
    if args.mixture_snapshot and args.action != 'quartet-support':
        cli.error('A mixture support intersection requires the private quartet job')
    guard(args.owner,args.owner+'/'+args.name)
    if not args.name.startswith('sc203-c3-v34-val-tables-'):
        cli.error('Expected a VAL evaluation tables job')
    if args.action in ('pack-scores', 'collect-score-index'):
        if not args.name.startswith(SCORE_PACK_PREFIX):
            cli.error('Expected a private mixture score pack name')
        if args.action == 'collect-score-index':
            collect(args.owner,args.name,{'index.json'},'val_score_pack',OUT/args.name)
        else:
            if not args.source_table:
                cli.error('Supply the private table naming the original mixture sources')
            from account_pool_c3 import metadata
            from kaggle_access import authenticate
            from live_capacity import read_only_retry
            api = authenticate(args.owner)
            spec = score_pack_spec(args.owner+'/'+args.name, args.source_table,
                                   lambda ref: read_only_retry(lambda: metadata(api,'kernel',ref)))
            refs = [args.source_table, *sorted(spec['score_sources'])]
            print('Packing',len(spec['score_sources']),'original mixture streams',flush=True)
            submit(args.owner,args.name,program(WORKER,spec,'val_score_pack'),kernels=refs,timeout=3600)
    elif args.action=='quartet-support':
        if not args.source_table or not args.name.startswith('sc203-c3-v34-val-tables-quartet-support-'):
            cli.error('Supply a source table and a separate quartet-support job name')
        spec = quartet_support_spec(args.owner+'/'+args.name, args.source_table)
        if args.mixture_snapshot:
            from sonic_mixture_coverage_v35 import frozen_vocal_mixture_support
            spec['mixture_rows'], spec['mixture_snapshot'] = frozen_vocal_mixture_support(*args.mixture_snapshot)
        from account_pool_c3 import metadata
        from kaggle_access import authenticate
        source = metadata(authenticate(args.owner), 'kernel', args.source_table)
        if not source['private'] or source['version'] != 1:
            raise ValueError('Expected version one of the private source table')
        worker = WORKER.with_name('sonic_quartet_coverage_v35.py')
        submit(args.owner,args.name,program(worker,spec,'val_tables'),kernels=[args.source_table],timeout=1800)
    elif args.action in ('pack-aliases', 'collect-aliases'):
        if not args.name.startswith(ALIAS_PACK_PREFIX):
            cli.error('Expected a private C3 VAL alias pack ref')
        if args.action == 'pack-aliases':
            sources = alias_pack_sources(args.native_x)
            spec = dict(ref=args.owner+'/'+args.name, alias_sources=sources)
            refs = set(sources)
            if args.alias_pack:
                bind_alias_pack(args.alias_pack, sources, spec, refs)
            submit(args.owner,args.name,program(WORKER,spec,'val_aliases'),kernels=sorted(refs),timeout=1800)
        else:
            collect(args.owner,args.name,{'index.json'},'val_aliases',OUT/args.name)
    elif args.action=='submit':
        spec,refs=specification(args)
        submit(args.owner,args.name,program(WORKER,spec,'val_tables'),kernels=refs,timeout=7200)
    else:
        collect_analysis(args.owner,args.name,tables=args.tables)
