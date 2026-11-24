"""Prepare frozen C1-171 waveform batches and score them on Kaggle when evaluation is released."""
import argparse
import csv
import fcntl
import hashlib
import json
from pathlib import Path
import re

from account_pool_c3 import val_eval_shared_output
from build_scoring_batch_v34 import ASSETS, WHEELS
from guard_c3 import guard, lease_record
from kaggle_v34 import program, collect, submit
from run_ext_assess_v35 import GRID, H, locator, mixture_runtime_files
from run_sonic_eval_v35 import EVALUATION_SHA, OUT, PIN, inspect_stage, named_shards, stage_spec
from run_sonic_native_scores_v35 import pinned_code
from run_sonic_selector_v35 import DESIGN, PIPELINE_SHA, REV, read_result
from sonic_val_population_v35 import git

WORKER = Path('src/lanes/c3/ext_assess_v35.py')
HELPER = WORKER.with_name('sonic_val_method_scores_v35.py')
ROLE = 'held_out_for_design'
SUPPORT = [0,1320960]


def checked_audio(loc, owners, stem, expected_path):
    locator(loc)
    owner, slug = loc['ref'].split('/')
    if (owner not in owners or not slug.startswith(stem) or loc['version']!=1
            or loc['path']!=expected_path or not re.fullmatch('[a-f0-9]{64}',loc.get('sha256',''))):
        raise ValueError('Unexpected frozen waveform locator')
    return loc


def released_rows(population, native, shared, stage_digest, kind, include_s, owners):
    if (shared['role']!=ROLE or shared['design_commit']!=DESIGN or shared['pipeline_sha256']!=PIPELINE_SHA
            or shared['roster_sha256']!=EVALUATION_SHA or shared['dataset_revision']!=REV
            or shared['stage_ref']!=native['ref'] or shared['stage_sha256']!=stage_digest
            or shared['scoring_support']!=SUPPORT or shared['native_frames']!=1323000):
        raise ValueError('Private releases belong to different VAL inputs')
    staged = {r['row_id']:r for r in native['rows']}
    pr5 = {r['row_id']:r for r in shared['rows']}
    if (staged.keys()!=pr5.keys() or len(pr5)!=len(shared['rows'])
            or pr5.keys()!={r['row_id'] for r in population}):
        raise ValueError('Evaluation releases do not cover the registered stage')
    rows, missing = {}, []
    for original in population:
        key, sid = original['row_id'],original['source_id']
        pair, pred = staged[key],pr5[key]
        if kind=='vocal' and original['vocal_label']!='vocal':
            continue
        if pred['source_id']!=sid or pair['source_id']!=sid or any(pred[k]!=original[k] for k in ('prompt','types')):
            raise ValueError('Evaluation conditioning differs for '+key)
        if pred['status']!='READY' or pair['status']!='READY':
            missing.append([key,'shared',pred['reason'] or pair['reason']])
            continue
        for asset,filename in [('x','X.flac'),('s','S.wav'),('latent','latents.npz')]:
            loc = pred[asset]
            checked_audio(loc,owners,'sc203-c3-v34-val-eval-pr5-',f'val_eval_pr5/items/{key}/{filename}')
            if not val_eval_shared_output('kernel',loc['ref']):
                raise ValueError('Invalid PR5 producer')
        if pred['x']['sha256']!=pair['x']['sha256']:
            raise ValueError('The released X differs from the native X')
        rows[key] = dict(row_id=key,source_id=sid,types=original['types'],prompt=original['prompt'],
                         effect='|'.join(original['types']),x=pred['x'],s=pred['s'],c=pair['c'],latent=pred['latent'],
                         arms={'S':pred['s']} if include_s else {})
    return rows,missing


def add_arm(item, arm, loc):
    if item['arms'].setdefault(arm,loc)!=loc:
        raise ValueError(f"Conflicting rendered waveform for {item['row_id']} {arm}")


HC1_FORMAT = ('checkpoint_sha256', 'export', 'frames', 'channels', 'sample_rate')


def read_hc1_arm(viewer, ref, manifest_sha):
    """Read only the issuing v1 manifest and its technical HTDemucs row report."""
    import requests
    from account_pool_c3 import metadata
    from kaggle_access import authenticate, output_pages

    guard(viewer)
    api = authenticate(viewer)
    wanted = {'hc1_val/manifest.json', 'hc1_val/arms/htdemucs.json'}
    fetched = {}
    for page in output_pages(api, ref):
        for item in page.files or ():
            if item.file_name not in wanted:
                continue
            try:
                response = requests.get(item.url, timeout=90)
                response.raise_for_status()
            except requests.RequestException as exc:
                raise RuntimeError(f'Cannot read H-C1 metadata {ref}/{item.file_name} ({type(exc).__name__})') from None
            fetched[item.file_name] = response.content
        if fetched.keys() == wanted:
            break
    if fetched.keys() != wanted or hashlib.sha256(fetched['hc1_val/manifest.json']).hexdigest() != manifest_sha:
        raise ValueError('The HTDemucs report and released H-C1 manifest could not be bound to the same version')
    meta = metadata(api, 'kernel', ref)
    if not meta['private'] or meta['version'] != 1:
        raise ValueError('Expected the released private H-C1 version 1')
    raw = fetched['hc1_val/arms/htdemucs.json']
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def bind_hc1_format(released, report):
    if report['arm'] != H or report['model'] != 'htdemucs':
        raise ValueError('Wrong original arm report for held-out H-C1')
    original = {r['row_id']: r for r in report['rows']}
    if len(original) != len(report['rows']):
        raise ValueError('Duplicate key in H-C1 arm report')
    identity = ('source_id', 'arm', 'separator', 'w', 'status', 'audio', 'reused', 'measurement_ref',
                'measurement_version', 'weight_sha256', 'types', 'prompt', 'x_sha256', 'latent_sha256')
    for row in released:
        if row['status'] != 'READY':
            yield row
            continue
        detail = original.get(row['row_id'])
        if (detail is None or not all(k in detail for k in HC1_FORMAT)
                or any(detail.get(k) != row[k] for k in identity)
                or any(k in row and row[k] != detail.get(k) for k in
                       (*HC1_FORMAT, 'x', 'native_x', 'latent', 'clip_start', 'clip_end', 'metadata_row_sha256'))):
            raise ValueError('Original H-C1 row differs from release: ' + row['row_id'])
        yield {**row, **{k: detail[k] for k in HC1_FORMAT}}


def add_hc1(rows, manifest, render_ref, upstream, freeze, owners, missing, *, read_arm=None):
    primary = freeze['primary_method']
    weights = {'htdemucs':freeze['separator_set']['weight_sha256']['htdemucs']}
    source = manifest['input_manifest']
    if (render_ref.split('/')[0] not in owners or not render_ref.split('/')[1].startswith('sc203-c2-v35-val-hc1-')
            or manifest['design_commit']!=DESIGN or manifest['role']!='VAL_PRIMARY'
            or manifest['selection_release']!='C1-171' or manifest['pipeline_sha256']!=PIPELINE_SHA
            or manifest['roster_sha256']!=EVALUATION_SHA or manifest['freeze']!=primary['freeze']
            or manifest['checkpoint_sha256']!=primary['checkpoint_sha256'] or manifest['w']!=.5
            or manifest['weights']!=weights or manifest['scoring_support']!=SUPPORT
            or (manifest['native_frames'],manifest['sample_rate'])!=(1323000,44100)
            or any(source.get(k)!=v for k,v in upstream.items())):
        raise ValueError('Expected the frozen primary H-C1 on this exact held-out PR5 manifest')
    released = [r for r in manifest['rows'] if r['row_id'] in rows]
    if any(r['status'] == 'READY' and not all(k in r for k in HC1_FORMAT) for r in released):
        if read_arm is None:
            raise ValueError('Compact H-C1 release requires its original HTDemucs row report')
        released = bind_hc1_format(released, read_arm())
    ready = set()
    for r in released:
        key = r['row_id']
        item = rows[key]
        if r['status']!='READY':
            missing.append([key,H,r['reason']])
            continue
        if (r['arm']!=H or r['source_id']!=item['source_id'] or r['separator']!='htdemucs' or r['w']!=.5
                or r['weight_sha256']!=weights['htdemucs'] or r['checkpoint_sha256']!=primary['checkpoint_sha256']
                or r['types']!=item['types'] or r['prompt']!=item['prompt']
                or r['x_sha256']!=item['x']['sha256'] or r['latent_sha256']!=item['latent']['sha256']
                or r['export']!='FLOAT' or (r['frames'],r['channels'],r['sample_rate'])!=(1323000,2,44100)):
            raise ValueError('Wrong primary render or conditioning for '+key)
        loc = checked_audio(r['audio'],owners,'sc203-c2-v35-val-hc1-',f'hc1_val/items/{key}/htdemucs/mix.wav')
        if ((not r['reused'] and loc['ref']!=render_ref) or r['measurement_ref']!=loc['ref']
                or r['measurement_version']!=loc['version']):
            raise ValueError('H-C1 waveform differs from its actual generating attempt')
        add_arm(item,H,loc)
        ready.add((key, H))
    return ready


def add_blend(rows, manifest, freeze, owners, missing):
    rule = freeze['evaluation']['matched_comparator']
    if (manifest['split']!='SONIC_VAL' or manifest['role']!=ROLE or manifest['freeze_commit']!=rule['freeze']
            or manifest['design_commit']!=DESIGN or manifest['dataset_revision']!=REV
            or manifest['evaluation_roster_sha256']!=EVALUATION_SHA or manifest['scoring_support']!=SUPPORT
            or manifest['kernel_ref'].split('/')[0] not in owners):
        raise ValueError('Expected a frozen VAL blend delivery')
    ready = set()
    for r in manifest['rows']:
        key = r['row_id']
        if key not in rows:
            continue
        item = rows[key]
        level = round(100*r['alpha'])
        if level not in GRID or abs(r['alpha']-level/100)>1e-12 or r['source_id']!=item['source_id']:
            raise ValueError('Wrong blend node or source for '+key)
        arm = 'S' if level==0 else 'X' if level==100 else f'BLEND_{level:03d}'
        if r['status']!='READY':
            missing.append([key,arm,r['reason']])
            continue
        origin = manifest['source_inputs'][key]
        if any(origin[a]!=item[a] for a in ('x','s')):
            raise ValueError('Blend inputs differ from the released X/S pair for '+key)
        if level in (0,100):
            if r['alias_of']!=arm or r['audio']!=item[arm.lower()]:
                raise ValueError('Incorrect VAL blend endpoint alias for '+key)
        else:
            if r['alias_of'] is not None:
                raise ValueError('Interior blend node marked as an alias')
            loc = checked_audio(r['audio'],owners,'sc203-c4-v35-val-blend-',f'c4-val-blend/{key}/a{level:03d}.wav')
            add_arm(item,arm,loc)
        ready.add((key, arm))
    return ready


def unresolved_releases(missing, ready):
    """Keep the distinct reasons for each slot unavailable in every input manifest."""
    reasons = {}
    for key, arm, reason in missing:
        slot = (key, arm)
        if slot not in ready:
            reasons.setdefault(slot, set()).add(reason or '')
    return [[key, arm, ' | '.join(sorted(filter(None, messages)))]
            for (key, arm), messages in sorted(reasons.items())]


def indexed_manifests(index_path, shards):
    """Use C4's published manifest list. A local checkpoint can precede its release."""
    index=json.loads(index_path.read_bytes())
    selected=set(shards)
    if selected-{r['shard_id'] for r in index['shards']}:
        raise ValueError('Unknown C4 evaluation shard')
    files=[]
    for shard in index['shards']:
        if selected and shard['shard_id'] not in selected:
            continue
        for issued in shard['manifests']:
            ref=issued['ref'];slug=ref.split('/')[1]
            if (issued['version']!=1 or issued['path']!='c4-val-blend/manifest.json'
                    or not re.fullmatch(r'sc203-c4-v35-val-blend-v[0-9]{3}-[0-9a-f]{12}-r[1-9][0-9]*',slug)):
                raise ValueError('Unexpected published C4 evaluation locator')
            path=index_path.parent.parent/'jobs'/slug.removeprefix('sc203-')/'collected'/issued['path']
            raw=path.read_bytes()
            manifest=json.loads(raw)
            if (hashlib.sha256(raw).hexdigest()!=issued['sha256'] or manifest['kernel_ref']!=ref
                    or manifest['shard_id']!=shard['shard_id'] or manifest['status']!=issued['status']):
                raise ValueError('Published C4 locator differs from the original manifest')
            files.append(path)
    return files


def specification(args):
    stage_bytes = args.stage.read_bytes()
    stage_ref = json.loads(stage_bytes)['ref']
    producer, stage_name = stage_ref.split('/')
    guard(producer,stage_ref)
    population = stage_spec(named_shards(stage_name))
    native = inspect_stage(args.stage,producer,stage_name,population)
    shared,digest = read_result(args.shared,EVALUATION_SHA,'sc203-c3-v34-val-eval-pr5-',ROLE)
    leases = lease_record()['leases']
    rows,missing = released_rows(population['rows'],native,shared,hashlib.sha256(stage_bytes).hexdigest(),
                                 args.kind,args.include_s,leases['C3'])
    def frozen(path):
        return git('show',PIN+':'+path).decode()
    freeze = json.loads(frozen('docs/v35/sonic_val/pipeline.json'))
    upstream = dict(ref=shared['ref'],version=1,path='val_eval_pr5/manifest.json',sha256=digest)
    inputs=[]
    ready = set()
    for render_ref,path in args.hc1:
        raw=Path(path).read_bytes()
        descriptor = dict(ref=render_ref, version=1, path='hc1_val/manifest.json',
                          sha256=hashlib.sha256(raw).hexdigest())
        def load_arm():
            report, report_sha = read_hc1_arm(args.owner, render_ref, descriptor['sha256'])
            descriptor['arm_report'] = dict(ref=render_ref, version=1, path='hc1_val/arms/htdemucs.json',
                                            sha256=report_sha)
            return report
        ready.update(add_hc1(rows,json.loads(raw),render_ref,upstream,freeze,leases['C2'],missing,
                             read_arm=load_arm))
        inputs.append(descriptor)
    paths=list(args.blend)
    if args.blend_index:
        paths.extend(indexed_manifests(args.blend_index,args.blend_shard))
    for path in dict.fromkeys(paths):
        raw=path.read_bytes()
        manifest=json.loads(raw)
        if not any(r['row_id'] in rows for r in manifest['rows']):
            continue
        ready.update(add_blend(rows,manifest,freeze,leases['C4'],missing))
        inputs.append(dict(ref=manifest['kernel_ref'],version=1,path='c4-val-blend/manifest.json',sha256=hashlib.sha256(raw).hexdigest()))
    rows = {key:item for key,item in rows.items() if item['arms']}
    if not rows:
        raise ValueError('No released method waveforms in the requested batch')
    refs = {stage_ref}
    for item in rows.values():
        refs.update(loc['ref'] for loc in item['arms'].values())
    worker=git('show',args.worker_pin+':'+str(WORKER)).decode() if args.worker_pin else WORKER.read_text()
    helper=git('show',args.worker_pin+':'+str(HELPER)).decode() if args.worker_pin else HELPER.read_text()
    helper_files = {HELPER.name:helper,'sonic_native_cache_v35.py':pinned_code(WORKER.with_name('sonic_native_cache_v35.py'))}
    if args.kind=='mix':
        files = dict(mixture_runtime_files(),**helper_files)
        pin,bundle = {},{}
        components = ['pq','fidelity']
        refs.add(ASSETS)
        datasets = [WHEELS]
    else:
        pin = json.loads(frozen('src/lanes/c3/eval/separator_pins.json'))
        bundle = json.loads(frozen('src/lanes/c3/eval/separator_sources.json'))
        files = dict(helper_files)
        for path in ['src/lanes/c3/eval/extractors.py','src/lanes/c3/eval/c1_runtime.py']:
            files[path] = frozen(path)
        for name in ['ext_codec_effects_v35.py','ext_codec_verify_v35.py']:
            files[name] = frozen('src/lanes/c3/'+name)
        files['localisation_metric_helpers.py'] = frozen('scripts/v29/localisation_metric_helpers.py')
        components = pin['models']
        refs.update(pin['kernel_sources'])
        datasets = pin['dataset_sources']
    role = dict(release='C1-183',role=ROLE,ref=args.owner+'/'+args.name,roster_sha256=EVALUATION_SHA,pipeline_sha256=PIPELINE_SHA,
                stage_ref=stage_ref,stage_sha256=hashlib.sha256(stage_bytes).hexdigest(),
                shared_ref=shared['ref'],shared_sha256=digest,scoring_support=SUPPORT,
                manifests=inputs,worker_sha256=hashlib.sha256(worker.encode()).hexdigest(),helper_sha256=hashlib.sha256(helper.encode()).hexdigest())
    recipe = hashlib.sha256(json.dumps([PIN,EVALUATION_SHA,args.kind,components,files,pin,bundle,worker],
                                       sort_keys=True).encode()).hexdigest()
    for ref in args.resume:
        owner,slug = ref.split('/')
        guard(owner,ref)
        if not slug.startswith('sc203-c3-v34-val-assess-'+args.kind+'-') or ref==args.owner+'/'+args.name:
            raise ValueError('Expected another private method checkpoint of this kind')
        refs.add(ref)
    spec = dict(account=args.owner,design=PIN,recipe=recipe,kind=args.kind,population=role,stage=stage_ref,
                rows=rows,catalog={item['source_id']:dict(credited_artist='') for item in rows.values()},
                pin=pin,bundle=bundle,components=components,files=files,resume=args.resume,
                missing_at_release=unresolved_releases(missing, ready),worker_seconds=args.seconds-300)
    return spec,sorted(refs),datasets,worker


def write_alias_inputs(path, cache_ref, scope):
    owner,slug=cache_ref.split('/')
    guard(owner,cache_ref)
    if not slug.startswith('sc203-c3-v34-val-native-x-') or not path.resolve().is_relative_to(OUT.resolve()):
        raise ValueError('Expected a C1-174 cache and a C3 evaluation output path')
    cache_bytes=(OUT/slug/'status.json').read_bytes()
    cache=json.loads(cache_bytes)
    original=cache['population']
    if (cache['release']!='C1-174' or cache['version']!=1 or original['role']!=ROLE
            or original['roster_sha256']!=EVALUATION_SHA or cache['scoring_support']!=SUPPORT
            or original['stage_ref']!=scope['stage_ref'] or original['stage_sha256']!=scope['stage_sha256']):
        raise ValueError('X cache and the published aliases belong to different native inputs')
    blends={m['ref']:m['sha256'] for m in scope['manifests'] if m['path']=='c4-val-blend/manifest.json'}
    if not blends:
        raise ValueError('Expected at least one published C4 manifest')
    descriptor=dict(version=1,cache=cache_ref,stage=scope['stage_ref'],shared=scope['shared_ref'],blends=sorted(blends),
                    metadata_sha256={cache_ref:hashlib.sha256(cache_bytes).hexdigest(),
                                     scope['stage_ref']:scope['stage_sha256'],scope['shared_ref']:scope['shared_sha256'],**blends})
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix('.tmp')
    temporary.write_text(json.dumps(descriptor,indent=2,sort_keys=True)+'\n')
    temporary.replace(path)


def record_terminal(owner, name, kind):
    folder=OUT/name
    path=folder/'status.json'
    if not path.is_file():
        return
    status=json.loads(path.read_bytes())
    ref=owner+'/'+name
    scope=status['population']
    if (status['numeric_values_released'] is not False or scope['ref']!=ref or scope['release']!='C1-183'
            or scope['role']!=ROLE or scope['scoring_support']!=SUPPORT or scope['roster_sha256']!=EVALUATION_SHA
            or scope['pipeline_sha256']!=PIPELINE_SHA or status['kind']!=kind):
        raise ValueError('Unexpected private method status')
    fields={'row_id','source_id','arm','component','metric','status','reason','clean_sha256','audio_sha256'}
    coverage=folder/'coverage.csv'
    ready=0
    cells=None
    if coverage.is_file():
        stage=OUT/scope['stage_ref'].split('/')[1]/'manifest.json'
        expected={r['row_id']:r for r in json.loads(stage.read_bytes())['rows']}
        shared=OUT/scope['shared_ref'].split('/')[1]/'manifest.json'
        issued={r['row_id']:r for r in json.loads(shared.read_bytes())['rows']}
        seen=set()
        components={}
        observed={}
        with coverage.open(newline='') as stream:
            reader=csv.DictReader(stream)
            if set(reader.fieldnames or ())!=fields:
                raise ValueError('Expected only technical per-metric coverage')
            for row in reader:
                slot=row['row_id'],row['arm'],row['metric']
                original=expected.get(row['row_id'])
                if (slot in seen or not original or original['source_id']!=row['source_id']
                        or original['c']['sha256']!=row['clean_sha256'] or not re.fullmatch('[a-f0-9]{64}',row['audio_sha256'])
                        or row['status'] not in ('READY','PENDING','UNDEFINED','ERROR')
                        or bool(row['reason'])==(row['status']=='READY')):
                    raise ValueError('Coverage duplicates a slot or has a different identity, validity or reason')
                if kind=='mix':
                    component={'pq':'pq','mel_ssim':'fidelity','mmsnr':'fidelity'}.get(row['metric'])
                else:
                    component=row['metric'] if row['metric'] in ('htdemucs','scnet_small','melband_kj') else None
                if row['component']!=component:
                    raise ValueError('Unexpected metric in C1-183 coverage')
                if row['arm']=='X' or (row['arm']=='S' and
                        (kind!='mix' or issued[row['row_id']]['s']['sha256']!=row['audio_sha256'])):
                    raise ValueError('Cached waveform differs from the canonical endpoint')
                seen.add(slot)
                components.setdefault((row['row_id'],row['arm'],component),set()).add(row['status'] in ('READY','UNDEFINED'))
                counts=observed.setdefault(row['metric'],dict(READY=0,PENDING=0,UNDEFINED=0,ERROR=0))
                counts[row['status']]+=1
        source_ids={expected[key]['source_id'] for key,_,_ in seen}
        if (observed!=status.get('by_metric') or any(len(v)!=1 for v in components.values())
                or sum(v=={True} for v in components.values())!=status['n_complete'] or len(components)!=status['n_requested']
                or len(source_ids)!=status['n_sources'] or len({key for key,_,_ in seen})!=status['n_variants']):
            raise ValueError('Private cache counters differ from per-row technical status')
        cells=len(seen)
        ready=sum(row['READY'] for row in observed.values())
    elif status['status']=='COMPLETE':
        raise ValueError('Missing coverage for a completed private method batch')
    observation=(f'{ready}/{cells} ô READY.' if cells is not None else
                 f"{status['n_complete']}/{status['n_requested']} thành phần có checkpoint.")
    print(name,status['status'],observation,flush=True)
    with (OUT.parent/'RUNS.csv').open('a+',newline='') as stream:
        fcntl.flock(stream,fcntl.LOCK_EX)
        stream.seek(0)
        reader=csv.DictReader(stream)
        if any(row['kaggle_ref']==ref for row in reader):
            return
        csv.DictWriter(stream,fieldnames=reader.fieldnames).writerow(dict(id=name,purpose='C1-183, điểm private '+kind,
            configuration='C1-171, C1-183, support [0,1320960), recipe '+status['recipe'],commit='C1 '+PIN,
            dataset=f"SonicMaster VAL, {status['n_sources']} bài/{status['n_variants']} biến thể",
            key_result=status['status']+' '+observation+f" Dùng lại {status['n_reused_components']} thành phần.",
            gpu_hours=status['gpu_hours'],claim_id='C3,H-C1',n_sources=status['n_sources'],
            kaggle_ref=ref,result_path=str(path)))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=('prepare','submit','collect'))
    cli.add_argument('owner')
    cli.add_argument('name')
    cli.add_argument('--kind',choices=('mix','vocal'),required=True)
    cli.add_argument('--stage',type=Path)
    cli.add_argument('--shared',type=Path)
    cli.add_argument('--hc1',nargs=2,action='append',default=[],metavar=('RENDER_REF','MANIFEST'))
    cli.add_argument('--blend',type=Path,action='append',default=[])
    cli.add_argument('--blend-index',type=Path,help='C4 rolling publication index')
    cli.add_argument('--blend-shard',action='append',default=[],help='Select specific published C4 shards from the index')
    cli.add_argument('--worker-pin',help='Exact C3 commit for original worker/helper bytes on a retry')
    cli.add_argument('--native-cache',help='Original C1-174 ref used with --aliases-out')
    cli.add_argument('--aliases-out',type=Path,help='Write the private analysis --native-x descriptor in prepare mode')
    cli.add_argument('--include-s',action='store_true',help='Score canonical S once in the mixture batch')
    cli.add_argument('--resume',action='append',default=[])
    cli.add_argument('--seconds',type=int,default=14400)
    args=cli.parse_args()
    if args.worker_pin and not re.fullmatch('[0-9a-f]{40}',args.worker_pin):
        cli.error('Use a full commit SHA for the score implementation')
    if args.blend_shard and not args.blend_index:
        cli.error('Shard selection requires the publication index')
    if bool(args.aliases_out)!=bool(args.native_cache) or (args.aliases_out and args.action!='prepare'):
        cli.error('Use --aliases-out and --native-cache together on prepare')
    guard(args.owner,args.owner+'/'+args.name)
    if not args.name.startswith('sc203-c3-v34-val-assess-'+args.kind+'-'):
        cli.error('Expected a private C3 held-out method scoring ref')
    if args.action=='collect':
        collect(args.owner,args.name,{'status.json','coverage.csv'},'val_method_scores',OUT/args.name,include_failed=True,
                optional_on_failure={'coverage.csv'})
        record_terminal(args.owner,args.name,args.kind)
    else:
        if not args.stage or not args.shared or args.seconds<=300 or (args.kind=='vocal' and args.include_s):
            cli.error('Supply the native and PR5 manifests. Vocal S/X reuse the localisation measurements.')
        spec,refs,datasets,worker=specification(args)
        source=program(WORKER,spec,'val_method_scores',worker_source=worker)
        print(args.kind,len(spec['rows']),'variants',sum(len(r['arms']) for r in spec['rows'].values()),
              'released waveforms',len(source.encode()),'kernel bytes',flush=True)
        if args.aliases_out:
            write_alias_inputs(args.aliases_out,args.native_cache,spec['population'])
        if args.action=='submit':
            submit(args.owner,args.name,source,kernels=refs,datasets=datasets,gpu=args.kind=='vocal',timeout=args.seconds)
