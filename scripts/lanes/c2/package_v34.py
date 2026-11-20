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


def package_job(args, spec, files, workers, entry, mounts, scope, result, collect):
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
        is_private=True, enable_gpu=True, enable_internet=False, dataset_sources=[], competition_sources=[],
        kernel_sources=list(dict.fromkeys(mounts))))
    write_json(folder / 'manifest.json', dict(
        lane='C2', authority_path='docs/lanes/c2/REQUEST_C2_v34.md', account=args.account, kernel_ref=ref,
        purpose=entry, data_scope=scope, claim_id=args.claim_id, code_commit=spec['code_commit'],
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


def train_s(args):
    base = JOBS / 'c2-iad-e3-r1'
    files, spec = bundle_files(base)
    spec['code_commit'] = subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip()
    spec['recipe']['x_source'] = 's_reencode'
    spec['smoke_steps'] = 2
    observed = read_json(base/'collected/iad-train/result.json')
    spec['trainable_parameters'] = observed['architecture']['trainable_parameters']
    mounts = read_json(base/'kernel-metadata.json')['kernel_sources']
    if args.resume_job:
        previous = JOBS / args.resume_job
        result = read_json(previous/'collected/iad-train/result.json')
        _, previous_spec = read_spec((previous/'run.py').read_text())
        if (result['status'] != 'RESUME_REQUIRED' or result.get('x_source') != 's_reencode'
                or result['step'] >= spec['recipe']['steps'] or previous_spec['recipe'] != spec['recipe']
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
    spec.update(profile='full', timeout_s=args.timeout, row_start=28, row_count=196)
    mounts = read_json(BASE_RENDER / 'kernel-metadata.json')['kernel_sources'][:3] + [WAVES, LATENTS]
    first_shard = 2
    if args.x_source != 'x':
        first_shard = 1
        spec['code_commit'] = subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip()
        pinned_control_code(files, spec['code_commit'])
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
        done = {p['name'] for p in previous['segments']}
        segments = [p for p in segments if p['name'] not in done]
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
    parser.add_argument('--task', choices=('render','train-s'), default='render')
    parser.add_argument('--x-source', choices=('x','s_reencode','shuffled'), default='x')
    parser.add_argument('--training-job')
    args = parser.parse_args()
    if not args.job_id.startswith('c2-v34-') or Path(args.job_id).name != args.job_id:
        parser.error('Expected a C2 v34 job ID')
    if args.task == 'train-s':
        if args.timeout < 14400:
            parser.error('Preserve the E3 14,400-second server window')
        train_s(args)
    else:
        expand_render(args)
