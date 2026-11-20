"""Package resumable experiments using the released E3 science and C3 cohorts."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib

from account_pool_c2 import c2_guard
from dispatch_io_c2 import read_json, write_json
from frozen_training import read_spec

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / 'scripts/lanes/c2'
OUT = ROOT / 'outputs/lanes/c2'
JOBS = OUT / 'jobs'
BASE_RENDER = JOBS / 'c2-iad-render-e3-p001-r1'
C3_PIN = 'a99d3003627b1c4c4ebfed32b5bed1f661c405bc'
WAVES = 'vanthinhh/sc203-c3-v33-stage-fit-r3'
LATENTS = 'cementtttt/sc203-c3-v33-latent-fit-p001-r2'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def cohort_release(ref, root_name):
    job = ref.split('/sc203-')[1]
    path = 'outputs/lanes/c3/jobs/' + job + '/collected/' + root_name + '/result.json'
    body = subprocess.check_output(['git', 'show', C3_PIN + ':' + path], cwd=ROOT)
    return json.loads(body), sha(body)


def bundle_files(folder):
    source = (folder / 'run.py').read_text()
    _, spec = read_spec(source)
    prefix = 'FILES=json.loads(zlib.decompress(base64.b64decode('
    line = next(line for line in source.splitlines() if line.startswith(prefix))
    packed = ast.literal_eval(line[len(prefix):-3])
    files = json.loads(zlib.decompress(base64.b64decode(packed)))
    return files, spec


def package_job(args, spec, files, workers, entry, mounts, scope, result, collect, *, gpu=True, datasets=()):
    ref = args.account + '/sc203-' + args.job_id
    c2_guard(args.account, ref)
    folder = JOBS / args.job_id
    if folder.parent != JOBS or folder.exists():
        raise ValueError('Expected an unused C2 job directory')
    spec['kernel_ref'] = ref
    spec['embedded_hashes'] = {name: sha(body.encode()) for name, body in files.items()}
    packed = base64.b64encode(zlib.compress(json.dumps(files).encode())).decode()
    script = ('import base64,json,zlib\nFILES=json.loads(zlib.decompress(base64.b64decode('
              + repr(packed) + ')))\nSPEC=json.loads(' + repr(json.dumps(spec)) + ')\n')
    script += '\n'.join((SCRIPTS / name).read_text() for name in workers) + '\n' + entry + '(SPEC,FILES)\n'
    compile(script, 'run.py', 'exec')
    folder.mkdir()
    (folder / 'run.py').write_text(script)
    write_json(folder / 'kernel-metadata.json', dict(
        id=ref, title=ref.split('/')[1], code_file='run.py', language='python', kernel_type='script',
        is_private=True, enable_gpu=gpu, enable_internet=False, dataset_sources=list(datasets), competition_sources=[],
        kernel_sources=list(dict.fromkeys(mounts))))
    if entry == 'main_render':
        planned_sources = sum(part['n_sources'] for part in spec['segments'])
        purpose = 'Render ' + spec.get('conditioning',{}).get('x_source','x') + ' at five strengths'
    elif entry == 'main_sonic':
        planned_sources, purpose = spec['recipe']['require_sources'], 'Train matched IAD-S'
    elif entry == 'main_w0_reference':
        planned_sources, purpose = 32, 'Compare off-path PCM with the FLOAT and PCM16 references'
    else:
        planned_sources = 4
        purpose = 'TRAIN and DEV_FIT mechanics: ' + spec.get('smoke_kind','prompt_vocal')
    write_json(folder / 'manifest.json', dict(
        lane='C2', authority_path='docs/lanes/c2/REQUEST_C2_v34.md', account=args.account, kernel_ref=ref,
        purpose=purpose, planned_sources=planned_sources, data_scope=scope, claim_id=args.claim_id, code_commit=spec['code_commit'],
        script_sha256=sha(script.encode()), timeout_s=args.timeout, status='PREPARED',
        created_utc=datetime.now(timezone.utc).isoformat(), result_path=result,
        collect_roots=sorted({p.split('/')[0] for p in collect}), collect_paths=collect))
    print(json.dumps(dict(folder=str(folder.relative_to(ROOT)), ref=ref, segments=len(spec.get('segments', [])))))


def pinned_control_code(files, commit):
    prefix = 'src/lanes/c2/'
    names = subprocess.check_output(
        ['git', 'ls-tree', '-r', '--name-only', commit, prefix+'iad'], cwd=ROOT, text=True).splitlines()
    for name in names:
        if name.endswith('.py'):
            files[name[len(prefix):]] = subprocess.check_output(['git','show',commit+':'+name], cwd=ROOT).decode()
    test = 'tests/lanes/c2/test_iad_attribution.py'
    files[Path(test).name] = subprocess.check_output(['git','show',commit+':'+test], cwd=ROOT).decode()


def w0_reference(args):
    request = read_json(OUT/'requests/v34_iads_devfit32_full.json')
    if request['split'] != 'DEV_FIT' or request['n_pairs'] != 224:
        raise ValueError('The completed IAD-S release is required')
    off = 'IAD_S_SONIC_w0000'
    items = []
    for row in request['items']:
        pin = row['arms'][off]
        if pin['pcm_float32_sha256'] != row['paired_correct_x'][off]['pcm_float32_sha256']:
            raise ValueError('Expected an identical off output across both systems')
        single = (len(row['types']) == 1 and row['types'][0] in {'dark','xband','comp','volume'}
                  and not row['hidden_clipping'][0])
        items.append(dict(row_id=row['row_id'], source_id=row['source_id'], off_path=pin['path'],
                          s_float_sha256=row['conditioning']['sha256'], focus=single or row['vocal_label']=='vocal'))
    render = [r for r in request['kernel_sources'] if r != WAVES]
    _, original = read_spec((BASE_RENDER/'run.py').read_text())
    mounts = [*render, original['latent']['kernel_ref'], LATENTS]
    spec = dict(items=items, checkpoint_sha256=request['renderer_provenance']['checkpoint_sha256'],
                code_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip())
    result = 'w0-reference/result.json'
    package_job(args, spec, {}, ['w0_reference_worker.py'], 'main_w0_reference', mounts, 'DEV_FIT',
                result, [result], gpu=False)


def train_s(args):
    base = JOBS / 'c2-iad-e3-r1'
    files, spec = bundle_files(base)
    spec['code_commit'] = subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip()
    spec['recipe']['x_source'] = 's_reencode'
    spec['recipe']['session_seconds'] = min(spec['recipe']['session_seconds'], args.timeout - 180)
    spec['smoke_steps'] = 2
    observed = read_json(base/'collected/iad-train/result.json')
    spec['trainable_parameters'] = observed['architecture']['trainable_parameters']
    mounts = read_json(base/'kernel-metadata.json')['kernel_sources']
    if args.resume_job:
        previous = JOBS / args.resume_job
        result = read_json(previous/'collected/iad-train/result.json')
        _, previous_spec = read_spec((previous/'run.py').read_text())
        if (result['status'] != 'RESUME_REQUIRED' or result.get('x_source') != 's_reencode'
                or result['step'] >= spec['recipe']['steps']
                or {k:v for k,v in previous_spec['recipe'].items() if k != 'session_seconds'}
                != {k:v for k,v in spec['recipe'].items() if k != 'session_seconds'}
                or previous_spec['c3_data'] != spec['c3_data']):
            raise ValueError('Expected a partial matching IAD-S run')
        spec['code_commit'] = previous_spec['code_commit']
        spec['resume'] = dict(kernel_ref=previous_spec['kernel_ref'], checkpoint_sha256=result['checkpoint_sha256'])
        mounts.append(previous_spec['kernel_ref'])
    pinned_control_code(files, spec['code_commit'])
    workers = ['k0_wheel_runtime.py', 'gpu_preflight.py', 'iad_sonic_worker.py']
    result = 'iad-train/result.json'
    collect = [result,'iad-train/control_smoke.json','iad-train/failure.json','iad-train/recipe.json']
    package_job(args, spec, files, workers, 'main_sonic', mounts, 'POOL_TRAIN', result, collect)


def round2_smoke(args):
    files, base = bundle_files(BASE_RENDER)
    commit = subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip()
    pinned_control_code(files, commit)
    feature = args.task == 'feature-smoke'
    test = 'tests/lanes/c2/' + ('test_feature_matching_v34.py' if feature else 'test_round2_method.py')
    files[Path(test).name] = subprocess.check_output(['git','show',commit+':'+test], cwd=ROOT).decode()
    spec = dict(runtime=base['runtime'], c3_data=base['training']['c3_data'], dev_latent=base['latent'],
                vae_config_sha256='858b6cce27aa1b2d1e8d331734d2d9690d9ea1dad2fb1e6bd23ee67a61058ad9',
                code_commit=commit, smoke_kind='feature_matching' if feature else 'prompt_vocal')
    mounts = [read_json(BASE_RENDER/'kernel-metadata.json')['kernel_sources'][0], spec['c3_data']['kernel_ref'],
              spec['dev_latent']['kernel_ref']]
    datasets = []
    workers = ['k0_wheel_runtime.py','iad_render_worker.py','round2_smoke_worker.py']
    if feature:
        workers.append('feature_smoke_worker.py')
        result='iad-feature-smoke/result.json'
    else:
        pin_path = 'ddc0f72a61a2cb8a05534eb97afb392c5a61f7da:src/lanes/c4/eval/separator_pins.json'
        c4 = json.loads(subprocess.check_output(['git','show',pin_path], cwd=ROOT))
        separator = dict(c4['analysis_wheels'])
        separator['submitit'] = next(w for w in c4['wheels']['files'] if w['package']=='submitit')
        spec['separator']=separator
        mounts.append('lquangnhtt/sc203-v25-t6-vocals-train198-r1')
        datasets=c4['dataset_sources']
        result='iad-round2-smoke/result.json'
    package_job(args,spec,files,workers,'main_round2_smoke',mounts,'POOL_TRAIN+DEV_FIT',result,[result],
                gpu=False,datasets=datasets)


def expand_render(args):
    files, spec = bundle_files(BASE_RENDER)
    wave, wave_sha = cohort_release(WAVES, 'c3-v33-waveforms')
    latent, latent_sha = cohort_release(LATENTS, 'c3-v33-latents')
    rows = wave['rows'][:224]
    ids = [row['row_id'] for row in rows]
    canonical = [json.loads(line)['row_id'] for line in files['DEV_FIT_rows.jsonl'].splitlines()][:224]
    four = read_json(BASE_RENDER / 'collected/iad-render/scoring_request.json')['items']
    if (ids != canonical or ids[:28] != [r['row_id'] for r in four]
            or ids[28:] != [r['row_id'] for r in latent['items']] or len(set(ids)) != 224
            or len({r['source_id'] for r in rows}) != 32 or any(r['split'] != 'DEV_FIT' for r in rows)
            or wave['split_lock_sha256'] != spec['dev']['split_lock_sha256']
            or latent['contract_sha256'] != spec['latent']['contract_sha256']):
        raise ValueError('Expected the ordered DEV_FIT4 and DEV_FIT196 releases under the E3 split')
    spec['dev'].update(kernel_ref=WAVES, result_sha256=wave_sha)
    first_latent = spec['latent'].copy()
    spec['latent'].update(kernel_ref=LATENTS, result_sha256=latent_sha)
    spec.update(profile='full', timeout_s=args.timeout, row_start=28, row_count=196, render_devices=args.render_devices)
    mounts = read_json(BASE_RENDER / 'kernel-metadata.json')['kernel_sources'][:3] + [WAVES, LATENTS]
    first_shard = 2
    if args.x_source != 'x':
        first_shard = 1
        spec['code_commit'] = subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip()
        spec['conditioning'] = {'x_source': args.x_source, 'shuffle_seed': 20333}
        mounts.append(first_latent['kernel_ref'])
        if args.x_source == 's_reencode':
            if not args.training_job:
                raise ValueError('An actual completed IAD-S checkpoint is required')
            trained = JOBS / args.training_job
            result = read_json(trained/'collected/iad-train/result.json')
            _, training_spec = read_spec((trained/'run.py').read_text())
            if (result['status'] != 'COMPLETE' or result['step'] != spec['training']['steps']
                    or result.get('x_source') != 's_reencode' or result['sources'] != 147
                    or training_spec['c3_data'] != spec['training']['c3_data']):
                raise ValueError('IAD-S training checkpoint differs from the E3 cohort or budget')
            spec['training'].update(kernel_ref=training_spec['kernel_ref'], checkpoint_sha256=result['checkpoint_sha256'])
            mounts[1] = training_spec['kernel_ref']
            spec['code_commit'] = training_spec['code_commit']
        pinned_control_code(files, spec['code_commit'])
    segments = []
    for shard in range(first_shard, 9):
        index = (shard - 1) * 28
        segments.append(dict(name=f'iad-{args.x_source}-p{shard:03d}', row_start=index, row_ids=ids[index:index+28],
                             n_sources=len({row['source_id'] for row in rows[index:index+28]})))
    if first_shard == 1:
        segments[0]['latent'] = first_latent
    if args.resume_job:
        prior = JOBS / args.resume_job
        previous = read_json(prior/'collected/iad-render-runtime/progress.json')
        if previous['checkpoint_sha256'] != spec['training']['checkpoint_sha256'] or previous['x_source'] != args.x_source:
            raise ValueError('Resume checkpoint or condition differs')
        prior_files, prior_spec = bundle_files(prior)
        if (prior_spec['kernel_ref'] != previous['kernel_ref']
                or prior_spec['training'] != spec['training'] or prior_spec['dev'] != spec['dev']
                or prior_spec['latent'] != spec['latent'] or prior_spec['strengths'] != spec['strengths']
                or prior_spec.get('conditioning', {}) != spec.get('conditioning', {})):
            raise ValueError('Resume requires the original model inputs, condition and strength grid')
        # The remaining source groups run the same numerical code as the finished groups.
        files = prior_files
        spec['code_commit'] = prior_spec['code_commit']
        proposed = {p['name']:p['row_ids'] for p in prior_spec['segments']}
        done = {p['name'] for p in previous['segments']}
        segments = [p for p in segments if proposed.get(p['name']) == p['row_ids'] and p['name'] not in done]
    if not segments:
        raise ValueError('All requested source groups have already completed')
    spec['segments'] = segments
    result = 'iad-render-runtime/result.json'
    collect = [result, 'iad-render-runtime/progress.json']
    collect.extend(p['name']+'/scoring_request.json' for p in segments)
    workers = ['k0_wheel_runtime.py', 'gpu_preflight.py', 'render_segments.py', 'iad_render_worker.py']
    package_job(args, spec, files, workers, 'main_render', mounts, 'DEV_FIT', result, collect)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job_id')
    parser.add_argument('--account', required=True)
    parser.add_argument('--timeout', type=int, default=10800)
    parser.add_argument('--claim-id', default='C1b')
    parser.add_argument('--resume-job')
    parser.add_argument('--task', choices=('render','train-s','round2-smoke','feature-smoke','w0-reference'), default='render')
    parser.add_argument('--x-source', choices=('x','s_reencode','shuffled'), default='x')
    parser.add_argument('--training-job')
    parser.add_argument('--render-devices',type=int,choices=(1,2),default=1)
    args = parser.parse_args()
    if not args.job_id.startswith('c2-v34-') or Path(args.job_id).name != args.job_id:
        parser.error('Expected a C2 v34 job ID')
    if args.task == 'train-s':
        if args.timeout <= 360:
            parser.error('Allow time for a training checkpoint and output finalization')
        train_s(args)
    elif args.task in ('round2-smoke','feature-smoke'):
        round2_smoke(args)
    elif args.task == 'w0-reference':
        w0_reference(args)
    else:
        expand_render(args)
