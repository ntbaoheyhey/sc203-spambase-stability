"""Prepare or run the held-out four-version vocal measurements from released C3 inputs."""
import argparse
import csv
import fcntl
import hashlib
import json
from pathlib import Path

from account_pool_c3 import val_eval_shared_output
from guard_c3 import guard
from kaggle_v34 import collect, program, submit
from run_sonic_eval_v35 import EVALUATION_SHA, OUT, PIN, inspect_stage, named_shards, stage_spec
from run_sonic_selector_v35 import DESIGN, PIPELINE_SHA, REV, read_result
from sonic_val_population_v35 import git

WORKER = Path('src/lanes/c3/sonic_val_localise_v35.py')
ROLE = 'held_out_for_design'
SUPPORT = [0,1320960]


def collect_localisation(owner, name):
    folder = OUT / name
    ref = owner + '/' + name
    state, fetched = collect(owner, name, {'status.json'}, 'val_localisation', folder,
                             include_failed=True, optional_on_failure={'status.json'}, allow_empty_failure=True)
    if state not in {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'}:
        return

    dataset = 'SonicMaster VAL vocal'
    result_path = 'https://www.kaggle.com/code/' + ref + '/log'
    configuration = 'C1-183, z(C), support [0,1320960)'
    measured_tracks = ''
    hours = 'UNKNOWN (no worker timing)'
    observation = f'{state}. Lần thu terminal này chưa có status.json để xác định số bài và GPU-giờ.'
    if 'status.json' in fetched:
        path = folder / 'status.json'
        status = json.loads(path.read_bytes())
        if (status['ref'] != ref or status['version'] != 1 or status['role'] != ROLE
                or status['roster_sha256'] != EVALUATION_SHA or status['scoring_support'] != SUPPORT
                or status['reference'] != 'z(C)'):
            raise ValueError('Localisation status belongs to another run or population')
        retained, requested = status['n_retained'], status['requested']
        ready, undefined, partial = status['n_ready'], status['n_undefined'], status['n_partial']
        missing, errors = status['n_missing_inputs'], status['n_errors']
        pending = requested - retained - missing - errors
        if (requested != 3 * status['n_variants']
                or min(ready, undefined, partial, missing, errors, pending) < 0
                or retained != ready + undefined + partial
                or not 0 <= status['n_reused'] <= retained <= requested):
            raise ValueError('Inconsistent localisation coverage')
        # A partial checkpoint reports the scoped track count, not how many distinct tracks it measured.
        if retained == requested:
            measured_tracks = status['n_tracks']
        elif retained == 0:
            measured_tracks = 0
        hours = status['gpu_hours']
        configuration += ', recipe ' + status['recipe']
        dataset += f", phạm vi {status['n_tracks']} bài/{status['n_variants']} biến thể"
        observation = (f"{state}, worker {status['status']}. Đã lưu {retained}/{requested} ô biến thể × bộ tách. "
                       f"{ready} READY, {undefined} UNDEFINED, {partial} PARTIAL, {status['n_reused']} tái dùng. "
                       f"{missing} thiếu đầu vào, {errors} lỗi và {pending} ô còn lại chưa có checkpoint.")
        result_path = str(path)
    with (OUT.parent / 'RUNS.csv').open('a+', newline='') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        reader = csv.DictReader(stream)
        if any(row['kaggle_ref'] == ref for row in reader):
            return
        csv.DictWriter(stream, fieldnames=reader.fieldnames).writerow(dict(
            id=name, purpose='C1-171/183, khoanh vùng giọng X/C/Cv/S', configuration=configuration,
            commit='C1 '+PIN, dataset=dataset, key_result=observation, gpu_hours=hours,
            claim_id='C3,H-C1', n_sources=measured_tracks, kaggle_ref=ref, result_path=result_path))


def paired_inputs(roster, stage, shared, codec, stage_digest):
    required = dict(role=ROLE,version=1,design_commit=DESIGN,roster_sha256=EVALUATION_SHA,
                    pipeline_sha256=PIPELINE_SHA,stage_ref=stage['ref'],scoring_support=SUPPORT)
    if (any(m.get(k)!=v for m in (shared,codec) for k,v in required.items())
            or shared['stage_sha256']!=stage_digest or shared['dataset_revision']!=REV
            or codec['ref']!=shared['ref'] or codec['recipe']!=shared['recipe']
            or shared['native_frames']!=1323000 or codec['native_frames']!=1323000):
        raise ValueError('Expected matching native, PR5 and clean-codec evaluation releases')
    native = {r['row_id']:r for r in stage['rows']}
    pr5 = {r['row_id']:r for r in shared['rows']}
    clean = {r['c']['sha256']:r for r in codec['rows']}
    if (set(native)!=set(pr5) or len(pr5)!=len(shared['rows']) or len(clean)!=len(codec['rows'])
            or len(pr5)!=shared['n_requested'] or sum(r['status']=='READY' for r in pr5.values())!=shared['n_ready']
            or len(clean)!=codec['n_requested'] or sum(r['status']=='READY' for r in clean.values())!=codec['n_ready']):
        raise ValueError('Released evaluation keys or counts differ')
    result = {}
    source_hashes = {}
    for item in roster:
        if item['vocal_label']!='vocal':
            continue
        key, sid = item['row_id'],item['source_id']
        pair, prediction = native[key],pr5[key]
        entry = dict(row_id=key,source_id=sid,reason='')
        result[key] = entry
        if pair['source_id']!=sid or any(prediction[k]!=item[k] for k in ('source_id','types','prompt')):
            raise ValueError('Row identity or conditioning differs')
        if pair['status']!='READY' or prediction['status']!='READY':
            entry['reason'] = pair['reason'] or prediction['reason'] or 'MISSING_X_C_OR_S'
            continue
        c = pair['c']
        match = clean.get(c['sha256'])
        if not match or match['status']!='READY':
            entry['reason'] = (match or {}).get('reason') or 'MISSING_CV'
            continue
        cv = match['cv']
        if (sid not in match['source_ids'] or prediction['x']['sha256']!=pair['x']['sha256']
                or match['c']['ref']!=stage['ref'] or match['c']['version']!=1
                or cv['path']!=f"val_eval_pr5/clean/{c['sha256']}/Cv_FLOAT.wav"):
            raise ValueError('The four versions do not share their native references')
        for asset, filename in [('x','X.flac'),('s','S.wav')]:
            if prediction[asset]['path']!=f'val_eval_pr5/items/{key}/{filename}':
                raise ValueError('Unexpected released PR5 waveform')
        for loc in (cv,prediction['x'],prediction['s']):
            if not val_eval_shared_output('kernel',loc['ref']) or loc['version']!=1 or len(loc['sha256'])!=64:
                raise ValueError('Unexpected original evaluation locator')
        pair_hash = (c['sha256'],cv['sha256'])
        if source_hashes.setdefault(sid,pair_hash)!=pair_hash:
            raise ValueError('A track has conflicting clean references')
        entry.update(c=c,cv=cv,x=prediction['x'],s=prediction['s'])
    return result


def specification(stage_path, shared_path, owner, name, resume, seconds):
    stage_raw = stage_path.read_bytes()
    stage_ref = json.loads(stage_raw)['ref']
    producer,stage_name = stage_ref.split('/')
    guard(producer,stage_ref)
    population = stage_spec(named_shards(stage_name))
    stage = inspect_stage(stage_path,producer,stage_name,population)
    shared,_ = read_result(shared_path,EVALUATION_SHA,'sc203-c3-v34-val-eval-pr5-',ROLE)
    codec = json.loads(shared_path.with_name('codec.json').read_bytes())
    rows = paired_inputs(population['rows'],stage,shared,codec,hashlib.sha256(stage_raw).hexdigest())
    if not any(not r['reason'] for r in rows.values()):
        raise ValueError('No released four-version VAL row')
    def frozen(path):
        return git('show',PIN+':'+str(path))
    pins_path = 'src/lanes/c3/eval/separator_pins.json'
    pin = json.loads(frozen(pins_path))
    bundle = json.loads(frozen('src/lanes/c3/eval/separator_sources.json'))
    contract = json.loads(frozen('docs/v35/sonic_val/pipeline.json'))['separator_set']
    if hashlib.sha256(frozen(pins_path)).hexdigest()!=contract['pinned_measurement_runtime']['sha256'] or list(pin['models'])!=contract['model_order']:
        raise ValueError('Measurement separators differ from the evaluation freeze')
    calibration = json.loads(frozen('outputs/v29/provenance/train_selection_residual_v29b.json'))['calibration']
    files = {p:frozen(p).decode() for p in ['src/lanes/c3/eval/extractors.py','src/lanes/c3/eval/c1_runtime.py']}
    for module in ['ext_assess_v35','ext_codec_effects_v35','ext_codec_verify_v35']:
        files[module+'.py'] = frozen('src/lanes/c3/'+module+'.py').decode()
    files['localisation_metric_helpers.py'] = frozen('scripts/v29/localisation_metric_helpers.py').decode()
    recipe = hashlib.sha256(json.dumps([PIN,pin,bundle,calibration,files,WORKER.read_text()],
                                        sort_keys=True,separators=(',',':')).encode()).hexdigest()
    refs = set(pin['kernel_sources']) | {stage_ref,shared['ref']}
    for item in rows.values():
        if not item['reason']:
            for asset in ('c','cv','s','x'):
                ref = item[asset]['ref']
                refs.add(ref)
    for ref in refs - set(pin['kernel_sources']):
        guard(ref.split('/')[0],ref)
    for ref in resume:
        producer,slug = ref.split('/')
        guard(producer,ref)
        if not slug.startswith('sc203-c3-v34-val-loc-') or ref==owner+'/'+name:
            raise ValueError('Expected an earlier held-out localisation run')
        refs.add(ref)
    spec = dict(ref=owner+'/'+name,stage=stage_ref,shared=shared['ref'],roster_sha256=EVALUATION_SHA,
                recipe=recipe,rows=rows,pin=pin,bundle=bundle,files=files,calibration=calibration,
                resume=resume,worker_seconds=seconds-300)
    return spec,sorted(refs),pin['dataset_sources']


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=('submit','collect'))
    cli.add_argument('owner')
    cli.add_argument('name')
    cli.add_argument('--stage',type=Path)
    cli.add_argument('--pr5',type=Path)
    cli.add_argument('--resume',action='append',default=[])
    cli.add_argument('--seconds',type=int,default=14400)
    args = cli.parse_args()
    guard(args.owner,args.owner+'/'+args.name)
    if not args.name.startswith('sc203-c3-v34-val-loc-'):
        cli.error('Expected a VAL localisation job')
    if args.action=='collect':
        collect_localisation(args.owner, args.name)
    else:
        if not args.stage or not args.pr5 or args.seconds<=300:
            cli.error('Supply both original manifests and sufficient worker time')
        spec,refs,datasets = specification(args.stage,args.pr5,args.owner,args.name,args.resume,args.seconds)
        submit(args.owner,args.name,program(WORKER,spec,'val_localisation'),kernels=refs,datasets=datasets,
               gpu=True,timeout=args.seconds)
