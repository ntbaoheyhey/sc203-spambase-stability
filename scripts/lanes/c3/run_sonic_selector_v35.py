"""Freeze the 24-track selector roster and stage only its original C/X on Kaggle."""
import argparse
import csv
import fcntl
import hashlib
import io
import json
import math
import re
from pathlib import Path

from sonic_val_population_v35 import OUT, REV, git, val_rows

DESIGN = 'e86c43c5171c26214ea84aa6e76497b2f732548b'
DATASET = 'amaai-lab/SonicMasterDataset'
ROLE = 'separator_selection'
ROSTER = OUT / 'selector24.json'
STAGE = Path('src/lanes/c3/sonic_selector_stage_v35.py')
RENDER = Path('src/lanes/c3/sonic_selector_pr5_v35.py')
TIMING = Path('src/lanes/c3/sonic_selector_timing_v35.py')
PR5_PIN = '83ce298eac92c06251fcd123d2893c618c89d58a'
PIPELINE_SHA = 'a25ea338d54805197e2f9c19f12700b74ce0944c6d890853a79ef8e0ebb3cc2e'
ROSTER_SHA = 'b385a95ee132fc4b9e82952b4bcc027a961e4609ca04595fb7b1ef4b189cbfee'


def roster():
    history_path = OUT / 'source_history.csv'
    raw = git('show', f'{DESIGN}:{history_path}')
    if raw != history_path.read_bytes():
        raise ValueError('VAL source roles differ from the design')
    history = list(csv.DictReader(io.StringIO(raw.decode())))
    rank = lambda sid: (hashlib.sha256(('SC203-VAL-SELECT-v1|' + sid).encode()).hexdigest(), sid)
    eligible = [r['source_id'] for r in history if r['outside_known_lists'] == r['vocal'] == 'True']
    selected = sorted(eligible, key=rank)[:24]
    held_out = {r['source_id'] for r in history if r['design_role'] == 'held_out_for_design'}
    if (len(eligible) != 237 or len(selected) != len(set(selected)) or len(held_out) != 307
            or set(selected) != {r['source_id'] for r in history if r['design_role'] == ROLE}
            or held_out.intersection(selected)):
        raise ValueError('Selector membership differs from the locked source roles')
    catalog = val_rows()
    rows = []
    for sid in selected:
        variants = sorted(catalog[sid], key=lambda r: r['row_id'])
        if [r['row_id'] for r in variants] != [f'{sid}_deg{i}' for i in range(1, 8)]:
            raise ValueError(f'Incomplete selector track {sid}')
        for r in variants:
            if (r['vocal_label'] != 'vocal' or r['inner_split'] != 'val' or r['sample_rate'] != 44100
                    or r['target_sample_rate'] != 44100 or r['clip_end'] - r['clip_start'] != 30
                    or not r['prompt'].strip()):
                raise ValueError(f'Invalid selector source metadata for {r["row_id"]}')
            rows.append(dict(r, parquet_path=f'data/{Path(r["metadata_shard"]).stem}.parquet'))
    return dict(design_commit=DESIGN, dataset=DATASET, revision=REV, role=ROLE,
                source_history_sha256=hashlib.sha256(raw).hexdigest(), source_ids=selected,
                n_sources=len(selected), n_variants=len(rows), n_held_out_sources=len(held_out),
                columns={'x': 'input_flac', 'c': 'gt_flac'}, native_frames=1323000,
                scoring_support=[0, 1320960], rows=rows)


def read_result(path, roster_sha, prefix, role=ROLE):
    from guard_c3 import guard
    raw = path.read_bytes()
    result = json.loads(raw)
    owner, slug = result['ref'].split('/')
    guard(owner, result['ref'])
    if (not slug.startswith(prefix) or result['version'] != 1 or result['role'] != role
            or result['roster_sha256'] != roster_sha or result['design_commit'] != DESIGN):
        raise ValueError('Wrong selector manifest')
    return result, hashlib.sha256(raw).hexdigest()


def record_pr5(directory, owner, name, *, allocation_only=False):
    from guard_c3 import ROOT, guard
    ref = owner+'/'+name
    guard(owner,ref)
    folder = directory/name
    check_path = folder/'hardware_check.json'
    check = json.loads(check_path.read_bytes()) if check_path.is_file() else {}
    path = check_path if allocation_only else folder/'manifest.json'
    if not path.is_file():
        return
    result = json.loads(path.read_bytes())
    if result['ref']!=ref or result['version']!=1:
        raise ValueError('PR5 ledger source differs from the private run')
    if allocation_only:
        if result['started_pr5'] or result['n_rendered']!=0:
            raise ValueError('Expected a zero-row timing allocation observation')
        hours,tracks = result['allocation_check_gpu_hours'],0
        role,config = 'C1-181',result['image']
        observed = f"{result['status']}, 0/168 hàng render. Kiểm thiết bị {result['allocation_check_s']:.6f} giây."
    else:
        role = result['role']
        config,tracks = result['recipe'],result['n_sources_ready']
        hours = result['gpu_hours'] + (check.get('allocation_check_gpu_hours') or 0.)
        observed = (f"{result['status']} {result['n_ready']}/{result['n_requested']} hàng READY, "
                    f"{result['n_new']} mới, {result['n_reused']} tái dùng. PR5 {result['pr5_worker_wall_s']:.6f} giây.")
        codec_path=folder/'codec.json'
        if codec_path.is_file():
            codec=json.loads(codec_path.read_bytes())
            if codec['ref']!=ref or codec['recipe']!=config:
                raise ValueError('Codec counts belong to another PR5 release')
            observed += f" Cv {codec['n_ready']}/{codec['n_requested']}."
    with (ROOT/'outputs/lanes/c3/RUNS.csv').open('a+',newline='') as stream:
        fcntl.flock(stream,fcntl.LOCK_EX)
        stream.seek(0)
        reader=csv.DictReader(stream)
        if any(row['kaggle_ref']==ref for row in reader):
            return
        csv.DictWriter(stream,fieldnames=reader.fieldnames).writerow(dict(id=name,purpose='SonicMaster PR5, '+role,
            configuration=config,commit='C1 '+DESIGN,dataset='SonicMaster VAL '+role,key_result=observed,
            gpu_hours=hours,claim_id='C3,H-C1',n_sources=tracks,kaggle_ref=ref,result_path=str(path.resolve().relative_to(ROOT.resolve()))))


def render_package(args, data, roster_sha, stage, stage_sha, *, evaluation=False):
    from job_c3 import IMAGE
    from run_ext_shared_v35 import CORE, RUNTIME, WHEELS
    from account_pool_c3 import selector_shared_output, val_eval_shared_output
    role = 'held_out_for_design' if evaluation else ROLE
    authorized = val_eval_shared_output if evaluation else selector_shared_output
    ref = args.owner + '/' + args.name
    if not authorized('kernel', ref) or data['role'] != role:
        raise ValueError('Unexpected VAL role or render ref')
    render_prefix = 'sc203-c3-v34-val-eval-pr5-' if evaluation else 'sc203-c3-v34-val-selector-pr5-24-'
    stage_roster = data['roster_sha256'] if evaluation else roster_sha
    by_key = {r['row_id']: r for r in stage['rows']}
    if len(by_key) != len(stage['rows']) or by_key.keys() != {r['row_id'] for r in data['rows']}:
        raise ValueError('Stage omitted registered selector rows')
    available = {k for k, r in by_key.items() if r['status'] == 'READY'}
    files = {}
    for name in git('ls-tree', '-r', '--name-only', PR5_PIN, '--', str(CORE)).decode().splitlines():
        if Path(name).suffix in ('.py', '.json', '.yaml', '.md', '.txt') or Path(name).name == 'LICENSE':
            files[name] = git('show', PR5_PIN + ':' + name).decode()
    files['ext_shared_v35.py'] = git('show', PR5_PIN + ':src/lanes/c3/ext_shared_v35.py').decode()
    if evaluation:
        from run_ext_codec_v35 import pinned as clean_pinned
        for name in ('__init__.py','data.py','model.py','train.py','checkpoint.py','round2.py','conditioning.py',
                     'c3_request.py','render.py','vendor/__init__.py','vendor/fullsong_chunking.py'):
            files['ext_oracle/' + name] = clean_pinned('src/lanes/c2/iad/' + name)
        files['sonic_val_codec_v35.py'] = (RENDER.parent/'sonic_val_codec_v35.py').read_text()
    worker_source = RENDER.read_text()
    if getattr(args,'registered_timing',False):
        if evaluation:
            raise ValueError('The separately timed attempt belongs to the selector role')
        worker_source += '\n_frozen_pr5_main = main\n' + TIMING.read_text()
        worker_source += '\ndef main(spec,out):\n    return timed_render(spec,out,_frozen_pr5_main)\n'
    recipe = hashlib.sha256(json.dumps([roster_sha, PIPELINE_SHA, PR5_PIN, files, IMAGE, worker_source],
                                       sort_keys=True).encode()).hexdigest()
    previous, used, clean_done = [], {}, set()
    kernels = {stage['ref'], RUNTIME}
    for path in args.previous_manifest:
        old, checksum = read_result(path, roster_sha, render_prefix, role)
        if old['recipe'] != recipe or {r['row_id'] for r in old['rows']} != by_key.keys():
            raise ValueError('Selector checkpoint uses another recipe')
        for row in old['rows']:
            if row['status'] == 'READY':
                key = row['row_id']
                if key in used and used[key] != row:
                    raise ValueError('Conflicting prior selector output')
                if key not in available or row['x']['sha256'] != by_key[key]['x']['sha256']:
                    raise ValueError('Selector stage differs from prior rendered X')
                used[key] = row
        source = dict(ref=old['ref'],sha256=checksum)
        if evaluation and path.with_name('codec.json').is_file():
            raw = path.with_name('codec.json').read_bytes()
            codec = json.loads(raw)
            if codec['ref'] != old['ref'] or codec['recipe'] != recipe or codec['role'] != role:
                raise ValueError('Clean reference checkpoint belongs to another run')
            source['codec_sha256'] = hashlib.sha256(raw).hexdigest()
            clean_done.update(r['c']['sha256'] for r in codec['rows'] if r['status']=='READY')
        previous.append(source)
        kernels.add(old['ref'])
    missing_clean = {by_key[k]['c']['sha256'] for k in available} - clean_done if evaluation else set()
    if not (available - used.keys() or missing_clean):
        raise ValueError('No new selector rows ready for PR5')
    bootstrap = json.loads(files[str(CORE / 'c1_metric_pins.json')])['offline_bootstrap']
    spec = dict(ref=ref, role=role, stage_roster_sha256=stage_roster, design_commit=DESIGN, recipe=recipe, image=IMAGE, revision=REV,
                pipeline_sha256=PIPELINE_SHA,
                roster_sha256=roster_sha, stage=stage['ref'], stage_sha256=stage_sha, items=data['rows'],
                files=files, previous=previous, worker_seconds=args.seconds - 300,
                offline_bootstrap=dict(bootstrap, account=args.owner),
                runtime_sha256='3e1c83a243629376639aa814aca6f0e896cd0855a9c02ec48cf60520b3bb4edb')
    return spec, worker_source, sorted(kernels), [WHEELS]


def submit_render(args, data, roster_sha, *, evaluation=False):
    from kaggle_v34 import program, submit
    role = 'held_out_for_design' if evaluation else ROLE
    prefix = 'sc203-c3-v34-val-eval-stage-' if evaluation else 'sc203-c3-v34-val-selector-stage24-'
    stage, digest = read_result(args.stage_manifest, data['roster_sha256'] if evaluation else roster_sha, prefix, role)
    spec, worker, kernels, datasets = render_package(args, data, roster_sha, stage, digest, evaluation=evaluation)
    source = program(RENDER, spec, 'val_eval_pr5' if evaluation else 'selector_pr5', worker_source=worker)
    submit(args.owner, args.name, source, kernels=kernels, datasets=datasets, gpu=True, timeout=args.seconds)


def release_stage(args, data, roster_sha):
    from account_pool_c3 import grant_outputs, selector_stage_output
    manifest, _ = read_result(OUT / args.name / 'manifest.json', roster_sha, 'sc203-c3-v34-val-selector-stage24-')
    ref = args.owner + '/' + args.name
    expected = {r['row_id']: r['source_id'] for r in data['rows']}
    rows = manifest['rows']
    if (manifest['ref'] != ref or not selector_stage_output('kernel', ref)
            or len(rows) != len(expected) or {r['row_id']: r['source_id'] for r in rows} != expected
            or (manifest['revision'], manifest['frames'], manifest['sample_rate'], manifest['channels'],
                manifest['scoring_support']) != (REV, 1323000, 44100, 2, [0,1320960])):
        raise ValueError('Unexpected staged selector keys, role or support')
    ready = [r for r in rows if r['status'] == 'READY']
    if not ready or len(ready) != manifest['n_ready'] or any(not r['reason'] for r in rows if r['status'] != 'READY'):
        raise ValueError('Invalid selector stage coverage')
    for row in ready:
        for role in ('x','c'):
            loc = row[role]
            if (row['reason'] or loc['ref'] != ref or loc['version'] != 1
                    or loc['path'] != f'selector_stage/items/{row["row_id"]}/{role.upper()}.flac'
                    or not re.fullmatch(r'[a-f0-9]{64}', loc['sha256'])):
                raise ValueError('Invalid original selector waveform locator')
    if args.viewer:
        grant_outputs(args.viewer, kernels=[ref])
    print(manifest['status'], len(ready), '/', len(rows), 'native selector pairs ready')


def release_render(args, data, roster_sha, *, evaluation=False, directory=None):
    from account_pool_c3 import grant_outputs, selector_shared_output, val_eval_shared_output
    role = 'held_out_for_design' if evaluation else ROLE
    authorized = val_eval_shared_output if evaluation else selector_shared_output
    prefix = 'sc203-c3-v34-val-eval-pr5-' if evaluation else 'sc203-c3-v34-val-selector-pr5-24-'
    layout = 'val_eval_pr5' if evaluation else 'selector_pr5'
    manifest, _ = read_result((directory or OUT) / args.name / 'manifest.json', roster_sha, prefix, role)
    ref = args.owner + '/' + args.name
    expected = {r['row_id']: r for r in data['rows']}
    if getattr(args,'registered_timing',False):
        check=json.loads(((directory or OUT)/args.name/'hardware_check.json').read_bytes())
        if (check['ref']!=ref or check['status']!='ELIGIBLE' or not check['started_pr5']
                or not manifest['hardware']['matches_registered_hardware']
                or manifest['hardware']['allocated_devices']!=check['cuda_devices']):
            raise ValueError('The timing chain needs the measured two-T4 upstream allocation')
    rows = {r['row_id']: r for r in manifest['rows']}
    if (manifest['ref'] != ref or manifest['pipeline_sha256'] != PIPELINE_SHA
            or manifest['dataset_revision'] != REV or manifest['scoring_support'] != [0, 1320960]
            or rows.keys() != expected.keys() or len(rows) != len(manifest['rows'])):
        raise ValueError('Selector release identity differs')
    refs = {ref}
    ready = 0
    for key, row in rows.items():
        if any(row[k] != expected[key][k] for k in ('source_id', 'types', 'prompt')):
            raise ValueError('Selector render metadata differs')
        if row['status'] != 'READY':
            if not row['reason']: raise ValueError('Missing reason on unavailable selector row')
            continue
        ready += 1
        parts = [row[k] for k in ('input_io_s', 'pr5_inference_s', 'output_io_s')]
        if (row['reason'] or not all(math.isfinite(v) and v >= 0 for v in parts)
                or not math.isclose(sum(parts), row['row_wall_s'], abs_tol=1e-6)):
            raise ValueError('Selector row timing differs')
        for asset, name in [('x','X.flac'), ('s','S.wav'), ('latent','latents.npz')]:
            loc = row[asset]
            if (not authorized('kernel', loc['ref']) or loc['ref'] != row['timing_ref']
                    or loc['version'] != 1 or loc['path'] != f'{layout}/items/{key}/{name}'
                    or not re.fullmatch(r'[a-f0-9]{64}', loc['sha256'])):
                raise ValueError('Invalid selector waveform or latent locator')
            refs.add(loc['ref'])
    if ready != manifest['n_ready'] or not ready:
        raise ValueError('No usable selector release or coverage mismatch')
    if args.viewer:
        grant_outputs(args.viewer, kernels=sorted(refs))
    print(manifest['status'], ready, '/', len(rows), role, 'rows ready')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=('roster', 'submit-stage', 'collect-stage', 'release-stage', 'submit-pr5', 'collect-pr5', 'release-pr5'))
    p.add_argument('owner', nargs='?')
    p.add_argument('name', nargs='?')
    p.add_argument('--resume', action='append', default=[])
    p.add_argument('--stage-manifest', type=Path)
    p.add_argument('--previous-manifest', action='append', type=Path, default=[])
    p.add_argument('--registered-timing',action='store_true',help='C1-180 separate two-T4 timing attempt')
    p.add_argument('--viewer', action='append', choices=('doanemily', 'hoangan269', 'hngnguynqucc'), default=[])
    p.add_argument('--seconds', type=int, default=5400)
    args = p.parse_args()
    if args.registered_timing and args.action not in ('submit-pr5','collect-pr5','release-pr5'):
        p.error('The timing allocation check applies to a PR5 selector run')
    if args.action == 'submit-pr5' and (not args.stage_manifest or args.seconds <= 300):
        p.error('submit-pr5 requires the collected stage manifest and more than 300 seconds')
    if args.viewer and args.action not in ('release-stage','release-pr5'):
        p.error('viewer grants apply only to verified selector outputs')
    if args.action == 'roster':
        data = roster()
        tmp = ROSTER.with_suffix('.tmp')
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n')
        tmp.replace(ROSTER)
        print(ROSTER, data['n_sources'], data['n_variants'], hashlib.sha256(ROSTER.read_bytes()).hexdigest())
        return
    if not args.owner or not args.name:
        p.error('Staging and collection require the owner and job name')
    from kaggle_v34 import collect, program, submit
    from guard_c3 import guard
    guard(args.owner, args.owner + '/' + args.name)
    if args.action == 'collect-stage':
        collect(args.owner, args.name, {'manifest.json'}, 'selector_stage', OUT / args.name, include_failed=True)
        return
    if args.action == 'collect-pr5':
        if args.registered_timing:
            collect(args.owner,args.name,{'hardware_check.json'},'selector_pr5',OUT/args.name,include_failed=True)
            path=OUT/args.name/'hardware_check.json'
            if not path.is_file():
                return
            check=json.loads(path.read_bytes())
            if check['ref']!=args.owner+'/'+args.name or check['protocol']!='C4-v35-015':
                raise ValueError('Unexpected allocation evidence')
            if not check['started_pr5']:
                print(check['status'],check['reason'],'0 rendered')
                record_pr5(OUT,args.owner,args.name,allocation_only=True)
                return
        collect(args.owner, args.name, {'manifest.json'}, 'selector_pr5', OUT / args.name, include_failed=True)
        record_pr5(OUT,args.owner,args.name)
        return
    raw = ROSTER.read_bytes()
    data = json.loads(raw)
    if hashlib.sha256(raw).hexdigest() != ROSTER_SHA or data != roster():
        raise ValueError('Selector inputs differ from the registered metadata')
    if args.action == 'submit-pr5':
        return submit_render(args, data, hashlib.sha256(raw).hexdigest())
    if args.action == 'release-stage':
        return release_stage(args, data, hashlib.sha256(raw).hexdigest())
    if args.action == 'release-pr5':
        return release_render(args, data, hashlib.sha256(raw).hexdigest())
    for ref in args.resume:
        owner, slug = ref.split('/')
        guard(owner, ref)
        if not slug.startswith('sc203-c3-v34-val-selector-stage-'):
            raise ValueError('Unexpected selector stage checkpoint')
    spec = dict(data, roster_sha256=hashlib.sha256(raw).hexdigest(), ref=args.owner + '/' + args.name,
                resume=args.resume, worker_seconds=5400)
    submit(args.owner, args.name, program(STAGE, spec, 'selector_stage'), kernels=args.resume,
           internet=True, timeout=6000)


if __name__ == '__main__':
    main()
