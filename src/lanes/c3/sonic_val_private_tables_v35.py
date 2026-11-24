"""Aggregate original private VAL score records. Only technical status is collected by default."""
import json
import hashlib
import math
from pathlib import Path
import sys
from tempfile import TemporaryDirectory


MIXTURE_STREAM = 'val_method_scores/mixture.jsonl'
SCORE_FILES = ('mixture.jsonl', 'records.jsonl', 'result.json')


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


def score_folder(root, ref):
    return root / 'sources' / hashlib.sha256(ref.encode()).hexdigest()


def write_score_pack(root, out, spec):
    """Preserve the original mixture export and component checkpoint together on Kaggle."""
    parent = spec['source_table']
    raw = mounted(root, parent['ref'], 'val_tables/status.json').read_bytes()
    table = json.loads(raw)
    if (hashlib.sha256(raw).hexdigest() != parent['status_sha256'] or table['ref'] != parent['ref']
            or table['status'] != 'COMPLETE' or table['role'] != 'held_out_for_design'):
        raise ValueError('The original private table differs from its published status')
    streams = table['inputs']
    sources = spec['score_sources']
    if (len(streams) != len(sources) or {s['ref'] for s in streams} != sources.keys()
            or any(s['kind'] != 'mixture' or s['path'] != MIXTURE_STREAM for s in streams)):
        raise ValueError('The pack must use the original mixture streams of the named table')
    packed = {}
    for ref, expected in sources.items():
        folder = mounted(root, ref, MIXTURE_STREAM).parent
        status_raw = (folder / 'status.json').read_bytes()
        status = json.loads(status_raw)
        result = json.loads((folder / 'result.json').read_bytes())
        if (expected['version'] != 1 or hashlib.sha256(status_raw).hexdigest() != expected['status_sha256']
                or status['numeric_values_released'] is not False or status['kind'] != 'mix'
                or status['population']['ref'] != ref or status['population']['role'] != 'held_out_for_design'
                or result['population'] != status['population'] or result['recipe'] != status['recipe']):
            raise ValueError(f'Original mixture checkpoint identity differs for {ref}')
        destination = score_folder(out, ref)
        destination.mkdir(parents=True, exist_ok=True)
        hashes = {}
        for name in SCORE_FILES:
            raw = (folder / name).read_bytes()
            (destination / name).write_bytes(raw)
            hashes[name] = hashlib.sha256(raw).hexdigest()
        packed[ref] = dict(expected, files=hashes)
    index = dict(ref=spec['ref'], version=1, source_table=parent, sources=packed)
    (out / 'index.json').write_text(json.dumps(index, indent=2, sort_keys=True) + '\n')


def packed_score_paths(root, locator, streams):
    if not locator:
        return {}
    path = mounted(root, locator['ref'], 'val_score_pack/index.json')
    raw = path.read_bytes()
    index = json.loads(raw)
    if (hashlib.sha256(raw).hexdigest() != locator['sha256'] or index['ref'] != locator['ref']
            or index['version'] != locator['version'] or index['version'] != 1):
        raise ValueError('Private score index differs from its collected version')
    requested = {s['ref'] for s in streams if s['kind'] == 'mixture' and s['path'] == MIXTURE_STREAM}
    paths = {}
    for ref in requested & index['sources'].keys():
        descriptor = index['sources'][ref]
        folder = score_folder(path.parent, ref)
        hashes = {name: hashlib.sha256((folder / name).read_bytes()).hexdigest() for name in SCORE_FILES}
        if descriptor['version'] != 1 or hashes != descriptor['files']:
            raise ValueError(f'Packed mixture files differ from the original hashes for {ref}')
        paths[ref] = folder / 'mixture.jsonl'
    return paths


def write_alias_pack(root, out, spec):
    """Copy released C4 metadata byte for byte on the private worker."""
    directory = out / 'manifests'
    directory.mkdir(parents=True, exist_ok=True)
    prior = packed_alias_paths(root, spec.get('alias_pack'))
    for ref, expected in spec['alias_sources'].items():
        path = prior[ref] if ref in prior else mounted(root, ref, 'c4-val-blend/manifest.json')
        raw = path.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if digest != expected or json.loads(raw)['kernel_ref'] != ref:
            raise ValueError(f'Original C4 manifest differs for {ref}')
        (directory / (digest + '.json')).write_bytes(raw)
    index = dict(ref=spec['ref'], version=1, manifest_sha256=spec['alias_sources'])
    if spec.get('alias_pack'):
        index['source_pack'] = spec['alias_pack']
    (out / 'index.json').write_text(json.dumps(index, sort_keys=True, indent=2) + '\n')


def packed_alias_paths(root, locator):
    if not locator:
        return {}
    index_path = mounted(root, locator['ref'], 'val_aliases/index.json')
    raw = index_path.read_bytes()
    index = json.loads(raw)
    if (hashlib.sha256(raw).hexdigest() != locator['sha256'] or index['ref'] != locator['ref']
            or index['version'] != locator['version'] or index['version'] != 1):
        raise ValueError('Private C4 alias index differs from its collected version')
    paths = {}
    for ref, digest in index['manifest_sha256'].items():
        if len(digest) != 64 or any(c not in '0123456789abcdef' for c in digest):
            raise ValueError('Invalid C4 manifest digest in private alias index')
        paths[ref] = index_path.parent / 'manifests' / (digest + '.json')
    return paths


def native_paths(root, batch, packed=None, *, native_text=None, staging=None):
    packed = packed or {}
    overrides = {ref: packed[ref] for ref in batch['blends'] if ref in packed}
    if native_text is not None:
        for ref in (batch['stage'], batch['shared']):
            raw = native_text[ref].encode('utf-8')
            path = staging / (hashlib.sha256(raw).hexdigest() + '.json')
            path.write_bytes(raw)
            overrides[ref] = path
    if overrides and 'metadata_sha256' not in batch:
        raise ValueError('Packed inputs require the original published descriptor hashes')
    roles={batch['cache']:'val_native_scores/status.json',batch['stage']:'val_eval_stage/manifest.json',
           batch['shared']:'val_eval_pr5/manifest.json',**{ref:'c4-val-blend/manifest.json' for ref in batch['blends']}}
    paths = {ref: overrides[ref] if ref in overrides else mounted(root, ref, name) for ref, name in roles.items()}
    if (batch.get('version',1)!=1 or ('metadata_sha256' in batch and
            {ref:hashlib.sha256(path.read_bytes()).hexdigest() for ref,path in paths.items()}!=batch['metadata_sha256'])):
        raise ValueError('The mounted original VAL releases differ from the published alias descriptor')
    return dict(cache_dir=paths[batch['cache']].parent,stage_path=paths[batch['stage']],shared_path=paths[batch['shared']],
                blend_paths=[paths[ref] for ref in batch['blends']])


def verify_method_checkpoint(path, rows, status, kind, *, population=None):
    """Check each method scalar against its original per-component private checkpoint."""
    raw={}
    original=read_records(path)
    for r in original:
        if population is not None and not population.includes(r['row_id']):
            continue
        slot=(r['row_id'],r['arm'],r['component'])
        if r['recipe']!=status['recipe'] or slot in raw:
            raise ValueError('Unexpected recipe or duplicate private method slot')
        raw[slot]=r
    used=set()
    for row in rows:
        metrics=(('pq','pq','pq'),('fidelity','mel_ssim','mel_ssim'),('fidelity','mmsnr','mmsnr')) if kind=='mixture' else (
            (row['separator'],'distance','d_to_C'),)
        for component,field,exported in metrics:
            slot=row['row_id'],row['arm'],component
            record=raw.get(slot)
            if not record:
                if row.get(exported) is not None or not row.get('reason'):
                    raise ValueError('Normalized value lacks its original observation')
                continue
            identity=record['input_identity']
            if (identity['role']!='held_out_for_design' or identity['support']!=[0,1320960]
                    or identity['source_id']!=row['source_id'] or identity['c']['sha256']!=row['clean_sha256']
                    or identity['audio']['sha256']!=row['audio_sha256']):
                raise ValueError('Normalized method source, support or waveform differs from the original')
            value=record['values'][field]
            if value!=row.get(exported) or (value is not None and not math.isfinite(value)):
                raise ValueError('Normalized method measurement differs from the original')
            if kind=='vocal':
                other=record['values']['distance_k4']
                if ((other is None)!=(value is None)
                        or (other is not None and (not math.isfinite(other) or abs(other-value)>2e-12))):
                    raise ValueError('Direct vocal measurement differs from its independent recomputation')
            used.add(slot)
    if used!=raw.keys() or len(original)!=status['n_complete']:
        raise ValueError('Missing normalized method checkpoint slots')
    return len(used)


def analyse(spec, root, out):
    from sonic_val_tables_v35 import ARMS, H, MODELS, write_registered_tables
    from sonic_val_eligibility_v35 import ANALYSIS_SHA, AnalysisPopulation
    if spec.get('analysis_manifest_sha256')!=ANALYSIS_SHA or 'analysis_row_ids' not in spec:
        raise ValueError('Unexpected VAL analysis manifest')
    population = AnalysisPopulation(spec['roster'],spec['analysis_row_ids'])
    measured = dict(localisation=[], mixture=[], vocal=[])
    reasons = {}
    method_missing = {'mixture':{},'vocal':{}}
    verified_components=0
    execution_components=0
    packed_scores = packed_score_paths(root, spec.get('score_pack'), spec['streams'])
    for source in spec['streams']:
        kind, ref, relative = source['kind'],source['ref'],source['path']
        if kind == 'mixture' and relative == MIXTURE_STREAM and ref in packed_scores:
            stream = packed_scores[ref]
        else:
            stream = mounted(root,ref,relative)
        rows=population.select(read_records(stream))
        measured[kind].extend(rows)
        if kind=='localisation':
            status = json.loads(stream.with_name('status.json').read_bytes())
            if (status['ref']!=ref or status['role']!='held_out_for_design' or status['scoring_support']!=[0,1320960]
                    or status['roster_sha256']!=spec['roster_sha256'] or status['reference']!='z(C)'):
                raise ValueError('Localisation status refers to another VAL run')
            for key,message in status['missing_rows'].items():
                if not population.includes(key):
                    continue
                for model in MODELS:
                    reasons[key,model] = message
            for packed,message in status['errors'].items():
                key,model = packed.split('|')
                if population.includes(key):
                    reasons[key,model] = message
        elif relative in ('val_method_scores/mixture.jsonl','val_method_scores/vocal.jsonl'):
            status = json.loads(stream.with_name('result.json').read_bytes())
            scope = status['population']
            if (scope['release']!='C1-183' or scope['role']!='held_out_for_design' or scope['ref']!=ref
                    or scope['scoring_support']!=[0,1320960] or scope['roster_sha256']!=spec['roster_sha256']
                    or status['kind']!=('mix' if kind=='mixture' else 'vocal')):
                raise ValueError('Method records belong to a different run, role or support')
            verified_components+=verify_method_checkpoint(stream.with_name('records.jsonl'),rows,status,kind,population=population)
            execution_components+=status['n_complete']
            for key,arm,message in status['missing_at_release']:
                if not population.includes(key):
                    continue
                for node in (H,*ARMS) if arm=='shared' else (arm,):
                    method_missing[kind][key,node]=message
    present = {(r['row_id'],r['separator']) for r in measured['localisation']}
    sources = {r['row_id']:r['source_id'] for r in population.rows}
    for kind,missing in method_missing.items():
        for (key,arm),message in missing.items():
            base = dict(row_id=key,source_id=sources[key],arm=arm,reason=message,release_missing=True)
            if kind=='mixture':
                measured[kind].append(base)
            else:
                measured[kind].extend(dict(base,separator=m,reference='z(C)') for m in MODELS)
    for (key,model),reason in reasons.items():
        if (key,model) not in present:
            measured['localisation'].append(dict(row_id=key,source_id=sources[key],separator=model,reference='z(C)',reason=reason))
    packed = packed_alias_paths(root, spec.get('alias_pack'))
    native_text = spec.get('native_manifest_text')
    with TemporaryDirectory() as staging:
        batches = [native_paths(root, batch, packed, native_text=native_text, staging=Path(staging))
                   for batch in spec['native_x']]
        tables = write_registered_tables(out,population,**measured,native_x_batches=batches,
                                        credits=spec['credits'],analyses=spec['analyses'],
                                        draws=spec['draws'],seed=spec['seed'],
                                        common_quartet=spec.get('common_quartet', False))
    status = dict(status='COMPLETE',role='held_out_for_design',ref=spec['ref'],roster_sha256=spec['roster_sha256'],
                  execution_manifest_sha256=spec['roster_sha256'],analysis_manifest_sha256=ANALYSIS_SHA,
                  registration=population.coverage(spec['credits']),
                  excluded_row_ids=sorted(population.execution.keys()-population.ids),
                  exclusion_reason='C1_186_HISTORICAL_RECORDING_GROUP',
                  execution_checkpoint_components=execution_components,eligible_method_components_verified=verified_components,
                  credit_sha256=spec['credit_sha256'],summary_rows={k:len(v) for k,v in tables.items()},
                  inputs=spec['streams'],native_x=spec['native_x'],original_method_components_verified=verified_components)
    if spec.get('common_quartet'):
        status['common_quartet'] = True
    if spec.get('alias_pack'):
        status['alias_pack'] = spec['alias_pack']
    if spec.get('score_pack'):
        status['score_pack'] = spec['score_pack']
    if native_text is not None:
        status['embedded_native_manifest_sha256'] = {
            ref: hashlib.sha256(raw.encode('utf-8')).hexdigest() for ref, raw in native_text.items()}
    (out/'status.json').write_text(json.dumps(status,indent=2,allow_nan=False)+'\n')


def main(spec, out):
    cwd = Path.cwd()
    root = cwd.parent/'input'
    if cwd.name!='working' or cwd.parent.name!='kaggle' or not root.is_dir():
        raise RuntimeError('Real VAL summary computation requires private Kaggle')
    if 'alias_sources' in spec:
        write_alias_pack(root, out, spec)
        return
    if 'score_sources' in spec:
        write_score_pack(root, out, spec)
        return
    for name,source in spec.pop('files').items():
        if Path(name).name!=name:
            raise ValueError('Unexpected table runtime path')
        Path(name).write_text(source)
    sys.path.insert(0,str(Path.cwd()))
    analyse(spec,root,out)
