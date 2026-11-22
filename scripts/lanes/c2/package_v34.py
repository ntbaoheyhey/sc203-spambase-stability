"""Package resumable experiments using the released E3 science and C3 cohorts."""
import argparse
import ast
import base64
import csv
from collections import Counter
from datetime import datetime, timezone
import hashlib
import io
import json
from math import isfinite
from pathlib import Path
import re
import subprocess
import zlib

from dispatch_io_c2 import read_json, write_json
from frozen_training import read_spec
from sonic_training_contract import ROUND2_VARIANTS, validate_round2_result

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / 'scripts/lanes/c2'
OUT = ROOT / 'outputs/lanes/c2'
JOBS = OUT / 'jobs'
BASE_RENDER = JOBS / 'c2-iad-render-e3-p001-r1'
C3_PIN = 'a99d3003627b1c4c4ebfed32b5bed1f661c405bc'
WAVES = 'vanthinhh/sc203-c3-v33-stage-fit-r3'
LATENTS = 'cementtttt/sc203-c3-v33-latent-fit-p001-r2'
C3_PROBE_STATS_PIN = 'fcf9785f6768863e2c510d4fad1aee32c4f1309f'
C2_PROMPT_VOCAL_RELEASE = '20a0783e9ca27de8b9af0ef89b47610d0acd067f'
C2_ROUND2_FREEZE = '358a4e64bb7094e3f13d962421bdbb89daa95906'
C2_ABLATION_RELEASE = '42eb71dbfa68bf430a00efe6f7a508f742b2b1c9'
E3_OFF_ARM = 'IAD_SONIC_w0000'
ABLATION_CLAIMS = {'no-prompt': 'H-C1', 'no-vocal': 'H-C2'}
QUALITY_TASKS = ('round2-quality', 'round2-xband-quality', 'round2-off-quality')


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
    from account_pool_c2 import c2_guard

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
        condition = spec.get('round2_variant', spec.get('conditioning',{}).get('x_source','x'))
        purpose = 'Render ' + condition + ' at five strengths'
    elif entry == 'main_sonic':
        planned_sources = spec['recipe']['require_sources']
        purpose = 'Train ' + spec.get('round2_variant', 'matched IAD-S')
    elif entry == 'main_w0_reference':
        planned_sources, purpose = 32, 'Compare off-path PCM with the FLOAT and PCM16 references'
    elif entry == 'main_val_primary':
        planned_sources = len({row['source_id'] for row in spec['rows']})
        purpose = 'Render original frozen H-C1 on C1-171 held-out VAL inputs'
    elif entry == 'main_selector':
        planned_sources = len({row['source_id'] for row in spec['rows']})
        purpose = 'Compare three input separators with the frozen H-C1 decoder on ' + scope
        if spec.get('selector_purpose') == 'timing_only':
            purpose = 'Measure the C1-181 linked two-T4 selector timing chain across three input separators'
    elif entry in ('main_ext_hc1','main_ext_resume'):
        planned_sources = len({row['source_id'] for row in spec['rows']})
        purpose = ('Check frozen H-C1 FLOAT replay and resume on four development effects'
                   if scope == 'DEV_FIT' else 'Render frozen H-C1, C1-163 shard ' + spec['shard_id'])
    elif entry == 'main_round2_probes':
        planned_sources = spec['probe_sources']
        purpose = 'Compare prompt-vocal with both ablations on the same fixed TRAIN windows'
    elif entry == 'main_round2_gates':
        planned_sources, purpose = 32, 'Measure learned gate shifts of the frozen full and no-prompt systems on DEV_FIT labels'
    elif entry == 'main_round2_selection':
        planned_sources, purpose = 28, 'Apply C2-141 to the prompt-vocal operating points on FOCUS'
    elif entry == 'main_round2_pq_support':
        planned_sources, purpose = 32, 'Count common PQ matches and distinct control strengths on the four frozen panels'
    elif entry == 'main_round2_reference':
        planned_sources, purpose = 32, 'Compare the frozen prompt-vocal point with E3 at fixed strengths and matched PQ'
    elif entry == 'main_round2_source_pairs':
        planned_sources, purpose = 32, 'Pair frozen prompt-vocal with ' + spec['control'] + ' by source at equal strength and matched panel PQ'
    elif entry == 'main_round2_quality':
        planned_sources = 32
        purpose = 'Measure how matching control PQ changes raw KL, LSD and ViSQOL contrasts and report FAD at equal strength'
        if spec.get('xband_only'):
            planned_sources, purpose = 28, 'Separate the locked xband contribution at FOCUS PQ from the quality effects at xband PQ'
            if not spec['panel_source_available']:
                planned_sources = len(set(spec['xband_members'].values()))
                purpose = 'Compare frozen systems at the PQ of the measured single-xband variants'
        elif spec.get('off_only'):
            purpose = 'Measure which songs gain ViSQOL with lower or preserved PQ when the frozen adapters are activated'
    elif entry == 'main_round2_stem':
        planned_sources, purpose = 17, 'Compare frozen prompt-vocal stem recovery with ' + spec['control'] + ' on vocal sources'
    elif entry == 'main_vocal_mix_sources':
        planned_sources = len(spec['members'])
        purpose = 'Count vocal songs improving on both mixture fidelities and three stem distances against the ablations'
        if spec.get('analysis') == 'pq-adjustment':
            purpose = 'Measure how moving each ablation to matched panel PQ changes the frozen mixture and vocal contrasts'
    elif entry == 'main_round2_xband':
        planned_sources, purpose = 8, 'Compare xband fidelity and cosine error at matched PQ against E3 and frozen blend'
    elif entry == 'main_round2_xband_panel':
        planned_sources, purpose = 32, 'Partition panel fidelity gaps into single-xband and remaining variants'
    else:
        planned_sources = 4
        purpose = 'TRAIN and DEV_FIT mechanics: ' + spec.get('smoke_kind','prompt_vocal')
    write_json(folder / 'manifest.json', dict(
        lane='C2', authority_path='docs/lanes/c2/REQUEST_C2_v34.md', account=args.account, kernel_ref=ref,
        purpose=purpose, planned_sources=planned_sources, data_scope=scope, claim_id=args.claim_id, code_commit=spec['code_commit'],
        script_sha256=sha(script.encode()), timeout_s=args.timeout, status='PREPARED',
        created_utc=datetime.now(timezone.utc).isoformat(), result_path=result,
        collect_roots=sorted({p.split('/')[0] for p in collect}), collect_paths=collect,
        **({'ext_request': 'SC203-20261122-C2', 'input_versions': spec['input_versions']}
           if entry in ('main_ext_hc1','main_ext_resume') else {}),
        **({'selector_request': spec['request'], 'input_versions': spec['input_versions']}
           if entry == 'main_selector' else {}),
        **({'selector_purpose': spec['selector_purpose'], 'input_manifest': spec['input_manifest']}
           if spec.get('selector_purpose') else {}),
        **({'primary_request': 'C1-171', 'input_versions': spec['input_versions']} if entry == 'main_val_primary' else {})))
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


def round2_probes(args):
    files = {}
    training = {}
    common_recipe = None
    if len(args.probe_jobs) != len(ROUND2_VARIANTS):
        raise ValueError('Expected the full arm and both ablations')
    for variant, job in zip(ROUND2_VARIANTS, args.probe_jobs):
        if Path(job).name != job or not job.startswith('c2-'):
            raise ValueError('Expected a C2 training job ID')
        folder = JOBS / job
        manifest = read_json(folder / 'manifest.json')
        if manifest['data_scope'] != 'POOL_TRAIN' or manifest['result_path'] != 'iad-train/result.json':
            raise ValueError(f'{job} must supply a TRAIN result')
        raw = (folder / 'collected' / manifest['result_path']).read_text()
        result = json.loads(raw)
        validate_round2_result(variant, result)
        recipe = read_json(folder / 'collected/iad-train/recipe.json')
        if recipe['seed'] != 20333 or recipe['probe_sources'] != 8:
            raise ValueError(f'{job} has a different seed or fixed TRAIN probe panel')
        matched = {key: recipe[key] for key in ('manifest_sha256', 'latent_contract_sha256', 'loss',
                                                 'lr', 'frames', 'halo_frames', 'accumulation')}
        if common_recipe is not None and matched != common_recipe:
            raise ValueError(f'{job} differs in the training data or reconstruction recipe')
        common_recipe = matched
        files[variant + '.json'] = raw
        training[variant] = dict(kernel_ref=manifest['kernel_ref'], checkpoint_sha256=result['checkpoint_sha256'])
    for name in ('compare_e3_training_losses.py', 'sonic_training_contract.py'):
        files['scripts/lanes/c2/' + name] = (SCRIPTS / name).read_text()
    helper = 'src/lanes/c3/devfit32_tables_v34.py'
    files[helper] = subprocess.check_output(['git', 'show', C3_PROBE_STATS_PIN + ':' + helper], cwd=ROOT, text=True)
    spec = dict(code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                stats_commit=C3_PROBE_STATS_PIN, training=training, probe_sources=8)
    output = 'round2-train-probes/'
    package_job(args, spec, files, ['round2_probe_worker.py'], 'main_round2_probes', [], 'POOL_TRAIN',
                output + 'result.json', [output + 'result.json', output + 'paired_train_probes.csv'], gpu=False)


def round2_gate_response(args):
    def released(pin, path):
        return subprocess.check_output(['git', 'show', pin + ':' + path], cwd=ROOT, text=True)

    probe_path = 'outputs/lanes/c2/jobs/c2-v34-r2-train-probes-r1/run.py'
    _, probes = read_spec(released(C2_ABLATION_RELEASE, probe_path))
    training = {key: probes['training'][key] for key in ('prompt-vocal', 'no-prompt')}
    request_dir = 'outputs/lanes/c2/requests/'
    full = json.loads(released(C2_PROMPT_VOCAL_RELEASE, request_dir + 'v34_r2_prompt_vocal_devfit32_full.json'))
    null = json.loads(released(C2_ABLATION_RELEASE, request_dir + 'v34_r2_no_prompt_devfit32_full.json'))
    for variant, request in [('prompt-vocal', full), ('no-prompt', null)]:
        if (request['split'] != 'DEV_FIT' or request['gate_eligible']
                or request['renderer_provenance']['checkpoint_sha256'] != training[variant]['checkpoint_sha256']):
            raise ValueError('Expected the checkpoint used for the published ' + variant + ' render')
    keys = ('row_id', 'source_id', 'types', 'hidden_clipping', 'vocal_label')
    members = [{k: r[k] for k in keys} for r in full['items']]
    files = {'request.json': json.dumps(dict(split=full['split'], gate_eligible=full['gate_eligible'], items=members))}
    full_job = JOBS / training['prompt-vocal']['kernel_ref'].split('/sc203-', 1)[1]
    sources, _ = bundle_files(full_job)
    for name in ('iad/__init__.py', 'iad/data.py', 'iad/round2.py'):
        files[name] = sources[name]
    selection_path = 'outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json'
    selected = json.loads(released(C2_ROUND2_FREEZE, selection_path))
    for name in ('devfit32_tables_v34.py', 'e0_focus_v34.py'):
        files[name] = released(selected['c3_commit'], 'src/lanes/c3/' + name)
    code = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    worker = 'round2_gate_worker.py'
    spec = dict(code_commit=code, worker_sha256=sha((SCRIPTS / worker).read_bytes()), training=training,
                freeze_commit=C2_ROUND2_FREEZE, selected_w=selected['selected_w'], seed=selected['seed'],
                draws=selected['draws'], request_commit=C2_PROMPT_VOCAL_RELEASE, stats_commit=selected['c3_commit'])
    result = 'round2-gates/result.json'
    package_job(args, spec, files, [worker], 'main_round2_gates', [x['kernel_ref'] for x in training.values()],
                'DEV_FIT', result, [result, 'round2-gates/gate_response.csv'], gpu=False)


def c3_score_directory(job):
    if Path(job).name != job or not job.startswith('sc203-c3-'):
        raise ValueError('Expected a released C3 DEV_FIT job directory')
    return 'outputs/lanes/c3/devfit32_v34/' + job


def operating_release(revision, job):
    root = c3_score_directory(job)
    pin = subprocess.check_output(['git', 'rev-parse', '--verify', '--end-of-options', revision + '^{commit}'],
                                  cwd=ROOT, text=True).strip()
    return pin, root


def supplement_quality_sources(primary, fast, full, grids, full_bypass):
    """Package an early ViSQOL release with the previously scored control curves."""
    fields = ('scope', 'source_id', 'arm', 'metric', 'n_variants', 'n_eligible', 'complete', 'value')
    rows = {}
    counts = {}

    def add(row):
        key = tuple(row[name] for name in fields[:4])
        if counts.setdefault(key[:2], int(row['n_eligible'])) != int(row['n_eligible']):
            raise ValueError(f'Different eligible variant counts for {key[:2]} across source tables')
        if key not in rows or rows[key]['complete'] != 'True':
            rows[key] = row

    for row in csv.DictReader(io.StringIO(primary)):
        if tuple(row[name] for name in fields[:4]) in rows:
            raise ValueError('Duplicate row in the early source table')
        add(row)
    controls = {arm for grid in grids.values() for arm in grid}
    for row in csv.DictReader(io.StringIO(fast)):
        if (row['arm'] in controls and row['metric'] in ('pq', 'mel_ssim', 'mmsnr', 'lsd', 'kl')
                and row['complete'] == 'True'):
            add(row)
    # All three frozen decoders produced the same PCM on every variant at w=0.
    for row in csv.DictReader(io.StringIO(full)):
        if row['arm'] == full_bypass and row['metric'] == 'visqol' and row['complete'] == 'True':
            for grid in grids.values():
                add(dict(row, arm=grid[0]))
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fields, extrasaction='ignore')
    writer.writeheader()
    writer.writerows(rows.values())
    return output.getvalue()


def stem_distances_release(revision, job):
    """Accept the immutable distance table when C3 has released it ahead of its next commit."""
    if revision.startswith('blob:'):
        root = c3_score_directory(job)
        oid = revision.removeprefix('blob:')
        if not re.fullmatch(r'(?:[0-9a-f]{40}|[0-9a-f]{64})', oid):
            raise ValueError('Expected a full Git blob ID for the released distances.jsonl')
        command = ['git', 'cat-file', 'blob', oid]
        pin = revision
    else:
        pin, root = operating_release(revision, job)
        command = ['git', 'show', pin + ':' + root + '/distances.jsonl']
    return pin, root, subprocess.check_output(command, cwd=ROOT, text=True)


def round2_selection(args):
    from select_round2_v35 import rows_for_rule

    pin, root = operating_release(*args.operating_release)
    files = {name: subprocess.check_output(['git', 'show', pin + ':' + root + '/' + name], cwd=ROOT, text=True)
             for name in ('operating_points.csv', 'operating_guards.csv')}
    path = 'outputs/lanes/c2/requests/v34_r2_prompt_vocal_devfit32_full.json'
    request = json.loads(subprocess.check_output(['git', 'show', C2_PROMPT_VOCAL_RELEASE + ':' + path], cwd=ROOT))
    rule = request['requested_comparisons']['operating_point']
    if not any(rows_for_rule(files['operating_points.csv'], rule)):
        raise ValueError('The C3 release contains no FOCUS operating points for the registered candidate')
    spec = dict(code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                c3_commit=pin, c3_output=root, rule=rule,
                request_commit=C2_PROMPT_VOCAL_RELEASE,
                checkpoint_sha256=request['renderer_provenance']['checkpoint_sha256'])
    output = 'round2-selection/result.json'
    package_job(args, spec, files, ['select_round2_v35.py'], 'main_round2_selection', [], 'DEV_FIT',
                output, [output], gpu=False)


def round2_reference(args, *, control=None, stem_releases=(), quality=False, xband_only=False, off_only=False):
    pin, root = operating_release(*args.operating_release)
    result_path = 'outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json'
    selection = json.loads(subprocess.check_output(['git', 'show', C2_ROUND2_FREEZE + ':' + result_path], cwd=ROOT))
    path = 'outputs/lanes/c2/requests/v34_r2_prompt_vocal_devfit32_full.json'
    request = json.loads(subprocess.check_output(['git', 'show', selection['request_commit'] + ':' + path], cwd=ROOT))
    comparisons = request['requested_comparisons']
    pairs = comparisons['reference']['per_strength']
    source_table = 'round_two_source_arm_metric.csv'
    panel_path = root + '/' + source_table
    files = {}
    if not xband_only or subprocess.check_output(
            ['git', 'ls-tree', '--name-only', pin, '--', panel_path], cwd=ROOT).strip():
        files[source_table] = subprocess.check_output(['git', 'show', pin + ':' + panel_path], cwd=ROOT, text=True)
    for name in ('devfit32_tables_v34.py', 'matched_power_v34.py', 'e0_focus_v34.py'):
        files[name] = subprocess.check_output(['git', 'show', pin + ':src/lanes/c3/' + name], cwd=ROOT, text=True)
    target = selection['selected_arm']
    spec = dict(code_commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                c3_commit=pin, c3_output=root, freeze_commit=C2_ROUND2_FREEZE, selected_arm=target,
                selected_w=selection['selected_w'], seed=selection['seed'], draws=selection['draws'],
                e3_grid=[pairs[arm] for arm in request['candidate_arms']], same_w_e3=pairs[target],
                frozen_e3=comparisons['operating_point']['frozen_reference'])
    if getattr(args, 'task', None) == 'round2-pq-support':
        plan = comparisons['round2_ablation']
        grids = {name: plan['controls'][claim] for name, claim in ABLATION_CLAIMS.items()}
        arms = {target, *(a for grid in grids.values() for a in grid)}
        band = subprocess.check_output(['git', 'show', pin + ':' + root + '/round_two_xband_variants.csv'],
                                       cwd=ROOT, text=True)
        for name, body, fields in [(source_table, files[source_table], None),
                                   ('xband_pq.csv', band, ['row_id', 'source_id', 'arm', 'pq'])]:
            reader = csv.DictReader(io.StringIO(body))
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=fields or reader.fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(r for r in reader if r['arm'] in arms and r.get('metric', 'pq') == 'pq')
            files[name] = output.getvalue()
        spec['control_grids'] = grids
        spec['xband_members'] = {r['row_id']: r['source_id'] for r in request['items'] if r['split'] == 'DEV_FIT'
                                 and r['types'] == ['xband'] and not r['hidden_clipping'][0]}
        files['joint_quality_v35.py'] = (SCRIPTS / 'joint_quality_v35.py').read_text()
        result = 'round2-pq-support/result.json'
        package_job(args, spec, files, ['round2_reference_worker.py'], 'main_round2_pq_support', [], 'DEV_FIT',
                    result, [result, 'round2-pq-support/pq_support.csv'], gpu=False)
        return
    if control is not None or quality:
        plan = comparisons['round2_ablation']
        target_grid = plan['target_grid']
        target_pin, target_root = selection['c3_commit'], selection['c3_output']
        if quality:
            # This release supplies measured full-system ViSQOL even when C3 publishes control scores separately.
            target_pin, target_root = operating_release('a7e312045e61573150567e8eed67f1077c78f987',
                                                         'sc203-c3-v34-hc1-operating-quality32-k4-r1')
        files['target.csv'] = subprocess.check_output(
            ['git', 'show', target_pin + ':' + target_root + '/' + source_table], cwd=ROOT, text=True)
        spec.update(control=control, target_release=[target_pin, target_root])
        if quality:
            for name in ('fad32.csv', 'frozen_ablation_fad_k4.csv', 'matched_lsd_visqol.csv'):
                path = root + '/' + name
                listed = subprocess.check_output(['git', 'ls-tree', '--name-only', pin, '--', path], cwd=ROOT, text=True)
                if listed.strip():
                    files[name] = subprocess.check_output(['git', 'show', pin + ':' + path], cwd=ROOT, text=True)
            grids = {name: plan['controls'][claim] for name, claim in ABLATION_CLAIMS.items()}
            spec.update(control_grids=grids, frozen_index=target_grid.index(target), include_kl=True)
            fast_release = getattr(args, 'fast_release', None)
            if fast_release:
                fast_pin, fast_root = operating_release(*fast_release)
                fast = subprocess.check_output(['git', 'show', fast_pin + ':' + fast_root + '/' + source_table],
                                               cwd=ROOT, text=True)
                files[source_table] = supplement_quality_sources(files[source_table], fast, files['target.csv'],
                                                                 grids, target_grid[0])
                spec['fast_release'] = [fast_pin, fast_root]
            folder = 'round2-quality/'
            result = folder + 'result.json'
            collect = [result]
            spec.update(xband_only=xband_only, off_only=off_only, panel_source_available=source_table in files)
            if not off_only:
                files['joint_quality_v35.py'] = (SCRIPTS / 'joint_quality_v35.py').read_text()
                collect.append(folder + 'joint_visqol.csv')
            if not xband_only:
                spec['off_arms'] = {name: [grid[spec['frozen_index']], grid[0]]
                                    for name, grid in {'prompt-vocal': target_grid, **grids}.items()}
                files['target_fad.csv'] = subprocess.check_output(
                    ['git', 'show', target_pin + ':' + target_root + '/fad32.csv'], cwd=ROOT, text=True)
                files['quality_off_v35.py'] = (SCRIPTS / 'quality_off_v35.py').read_text()
                collect.extend([folder + 'off_quality.csv', folder + 'off_quality_sources.csv'])
                if not off_only:
                    collect.extend([folder + 'panel_quality.csv', folder + 'paired_sources.csv'])
            band_table = '/round_two_xband_variants.csv'
            band_pin, band_root = pin, root
            separate_band = getattr(args, 'xband_release', None)
            if separate_band:
                band_pin, band_root = operating_release(*separate_band)
            has_band = not off_only and subprocess.check_output(
                ['git', 'ls-tree', '--name-only', band_pin, '--', band_root + band_table], cwd=ROOT, text=True).strip()
            if has_band:
                spec['xband_control_release'] = [band_pin, band_root]
                spec['xband_members'] = {r['row_id']: r['source_id'] for r in request['items'] if r['split'] == 'DEV_FIT'
                                         and r['types'] == ['xband'] and not r['hidden_clipping'][0]}
                for name, rev, directory in [('xband_target.csv', target_pin, target_root),
                                             ('xband_controls.csv', band_pin, band_root)]:
                    files[name] = subprocess.check_output(['git', 'show', rev + ':' + directory + band_table], cwd=ROOT, text=True)
                for name in ('blend_grid_v34.py', 'blend_extension_matched_pq.py', 'xband_source_sensitivity.py',
                             'xband_panel_contribution.py', 'xband_matched_error.py', 'xband_quality_v35.py'):
                    files['scripts/lanes/c2/' + name] = (SCRIPTS / name).read_text()
                collect.extend([folder + 'xband_quality.csv', folder + 'xband_joint.csv'])
            elif xband_only or separate_band:
                raise ValueError('The selected release does not contain the locked xband variant table')
            package_job(args, spec, files, ['round2_reference_worker.py'], 'main_round2_quality', [], 'DEV_FIT',
                        result, collect, gpu=False)
            return
        if control == 'both':
            if not stem_releases:
                raise ValueError('Both ablations require their measured stem releases')
            spec['joint_grids'] = {name: plan['controls'][claim] for name, claim in ABLATION_CLAIMS.items()}
            package_round2_stem(args, spec, files, request, stem_releases)
            return
        if control == 'e3':
            reference, grid = 'E3', spec['e3_grid']
        else:
            reference = ABLATION_CLAIMS[control]
            grid = plan['controls'][reference]
        same_w = grid[target_grid.index(target)]
        spec.update(contrast=reference, control_grid=grid, same_w_control=same_w)
        if stem_releases:
            package_round2_stem(args, spec, files, request, stem_releases)
            return
        coverage = {'mel_ssim': set(), 'mmsnr': set()}
        for row in csv.DictReader(io.StringIO(files[source_table])):
            if (row['arm'] == same_w and row['metric'] in coverage and row['complete'] == 'True'
                    and row['value'] and row['n_variants'] == row['n_eligible']):
                coverage[row['metric']].add((row['scope'], row['source_id']))
        if not coverage['mel_ssim'].intersection(coverage['mmsnr']):
            raise ValueError(f'The {control} score release lacks scores at the frozen strength')
        folder = 'round2-source-pairs/'
        result = folder + 'result.json'
        package_job(args, spec, files, ['round2_reference_worker.py'], 'main_round2_source_pairs', [], 'DEV_FIT',
                    result, [result, folder + 'paired_sources.csv'], gpu=False)
        return
    result = 'round2-e3-reference/result.json'
    package_job(args, spec, files, ['round2_reference_worker.py'], 'main_round2_reference', [], 'DEV_FIT',
                result, [result], gpu=False)


def reuse_w0_stems(control_request, off_arm, e3_rows, measured, anchors):
    """Reuse an E3 measurement only for its delivered PCM-identical off output."""
    reference = control_request.get('requested_comparisons', {}).get('reference', {})
    if (not off_arm.endswith('_w0000') or not reference.get('reuse_existing_scores')
            or reference.get('per_strength', {}).get(off_arm) != E3_OFF_ARM):
        return [], 0
    pins = {}
    for item in control_request['items']:
        original = item.get('paired_correct_x', {}).get(off_arm)
        output = item['arms'].get(off_arm, {})
        pcm = output.get('pcm_float32_sha256')
        if pcm and original and original.get('pcm_float32_sha256') == pcm:
            pins[item['source_id'], item['row_id'], item['arms']['C']['sha256'], original['sha256']] = output

    reused, ambiguous = {}, set()
    for row in e3_rows:
        key, model = row['row_id'], row['model']
        pin = pins.get((row['source_id'], key, row['clean_sha'], row.get('arm_sha')))
        if (pin is None or row['arm'] != E3_OFF_ARM or not row.get('recipe')
                or row['distance'] is None or not isfinite(row['distance'])
                or (key, off_arm, model) in measured
                or (key, model, row['clean_sha'], row['recipe']) not in anchors):
            continue
        alias = dict(row, arm=off_arm, arm_sha=pin['sha256'], pcm_float32_sha256=pin['pcm_float32_sha256'],
                     measured_arm=E3_OFF_ARM, measured_arm_sha=row['arm_sha'])
        cell = key, model
        previous = reused.setdefault(cell, alias)
        if (previous['distance'], previous['recipe']) != (row['distance'], row['recipe']):
            ambiguous.add(cell)
    # An ambiguous optional knot does not invalidate measured positive-strength pairs.
    return [row for cell, row in reused.items() if cell not in ambiguous], len(ambiguous)


def package_round2_stem(args, spec, source_files, request, stem_releases):
    """Embed published mix PQ and measured stem distances for the requested decoder reference."""
    def released(pin, path):
        return subprocess.check_output(['git', 'show', pin + ':' + path], cwd=ROOT, text=True)

    target = spec['selected_arm']
    grids = spec.get('joint_grids') or {spec['control']: spec['control_grid']}
    grid_arms = set().union(*grids.values())
    target_arms = {'S', target}
    arms = target_arms | grid_arms
    members = [{key: r[key] for key in ('source_id', 'row_id', 'vocal_label')} for r in request['items']]
    vocal_rows = {r['row_id']: r['source_id'] for r in members if r['vocal_label'] == 'vocal'}
    groups = {}
    for key, sid in vocal_rows.items():
        groups.setdefault(sid, []).append(key)
    files = {'request.json': json.dumps(dict(split=request['split'], gate_eligible=request['gate_eligible'], items=members))}
    for name in ('devfit32_tables_v34.py', 'matched_power_v34.py', 'e0_focus_v34.py'):
        files['src/lanes/c3/' + name] = source_files[name]
    programs = ('compare_vocal_matched_pq', 'compare_vocal_operating_points', 'compare_condition_pq_v34',
                'compare_pq_controls_v34', 'blend_extension_matched_pq', 'blend_grid_v34')
    for name in programs:
        path = 'scripts/lanes/c2/' + name + '.py'
        files[path] = released(spec['code_commit'], path)

    pq = io.StringIO()
    writer = csv.DictWriter(pq, fieldnames=('scope', 'source_id', 'arm', 'metric', 'n_variants', 'n_eligible', 'value'),
                            extrasaction='ignore', lineterminator='\n')
    writer.writeheader()
    pq_keys = set()
    for table, wanted in [('target.csv', target_arms), ('round_two_source_arm_metric.csv', grid_arms)]:
        for row in csv.DictReader(io.StringIO(source_files[table])):
            sid = row['source_id']
            if (row['metric'] == 'pq' and row['arm'] in wanted and sid in groups and row['complete'] == 'True'
                    and row['value'] and int(row['n_variants']) == int(row['n_eligible']) == len(groups[sid])
                    and row['scope'] in ('vocal_panel', 'DEV_FIT32')):
                writer.writerow(row)
                pq_keys.add((sid, row['arm']))
    files['pq.csv'] = pq.getvalue()

    models = ('htdemucs', 'scnet_small', 'melband_kj')
    measured, distance_rows, pins = set(), [], []
    e3_rows, anchors = [], set()
    for revision, job in stem_releases:
        pin, root, distances = stem_distances_release(revision, job)
        pins.append([pin, root])
        for line in distances.splitlines():
            row = json.loads(line)
            key, arm, model = row['row_id'], row['arm'], row['model']
            if (key not in vocal_rows or vocal_rows[key] != row['source_id']
                    or model not in models or row['distance'] is None):
                continue
            if arm in arms and (arm != 'S' or row.get('floor') is not None):
                measured.add((key, arm, model))
                distance_rows.append(line)
                if arm == 'S':
                    anchors.add((key, model, row['clean_sha'], row['recipe']))
            elif arm == E3_OFF_ARM:
                e3_rows.append(row)

    reuse_by_control = {}
    fixed_controls = set()
    for control, grid in grids.items():
        off_arm, = [arm for arm in grid if arm.endswith('_w0000')]
        same_w, = [arm for arm in grid if arm.rsplit('_', 1)[1] == target.rsplit('_', 1)[1]]
        fixed_controls.add(same_w)
        reuse = dict(source_arm=E3_OFF_ARM, control_arm=off_arm, distances=0, variants=0, ambiguous_distances=0)
        reuse_by_control[control] = reuse
        if control == 'e3' or all((r['row_id'], off_arm, r['model']) in measured for r in e3_rows):
            continue
        control_name = control.replace('-', '_')
        control_path = f'outputs/lanes/c2/requests/v34_r2_{control_name}_devfit32_full.json'
        control_request = json.loads(released(C2_ABLATION_RELEASE, control_path))
        reused, ambiguous = reuse_w0_stems(control_request, off_arm, e3_rows, measured, anchors)
        for row in reused:
            measured.add((row['row_id'], off_arm, row['model']))
            distance_rows.append(json.dumps(row, allow_nan=False))
        reuse.update(distances=len(reused), variants=len({row['row_id'] for row in reused}),
                     ambiguous_distances=ambiguous, request=[C2_ABLATION_RELEASE, control_path])
    if 'joint_grids' in spec:
        spec['w0_reuse_by_control'] = reuse_by_control
    else:
        spec['w0_reuse'] = reuse_by_control[spec['control']]

    def covered_sources(wanted):
        return sum(all((sid, arm) in pq_keys for arm in wanted)
                   and all((key, arm, model) in measured for key in keys for arm in wanted for model in models)
                   for sid, keys in groups.items())

    fixed_sources = covered_sources(target_arms | fixed_controls)
    if not fixed_sources:
        raise ValueError('No shared vocal source with mix PQ and three measured separators at the frozen strength')
    files['distances.jsonl'] = '\n'.join(distance_rows) + '\n'
    spec['stem_releases'] = pins
    spec['fixed_sources'], spec['grid_sources'] = fixed_sources, covered_sources(arms)
    if 'joint_grids' in spec and not spec['grid_sources']:
        raise ValueError('Joint comparison requires a shared vocal source with both complete control grids')
    folder = 'round2-stem/'
    result = folder + 'result.json'
    package_job(args, spec, files, ['round2_stem_worker.py'], 'main_round2_stem', [], 'DEV_FIT',
                result, [result, folder + 'paired_stems.csv'], gpu=False)


def round2_vocal_mix_sources(args, *, adjustment=False):
    pin, root = operating_release(*args.operating_release)

    def read(revision, path):
        return subprocess.check_output(['git', 'show', revision + ':' + path], cwd=ROOT, text=True)

    request_path = 'outputs/lanes/c2/requests/v34_r2_prompt_vocal_devfit32_full.json'
    request = json.loads(read(C2_PROMPT_VOCAL_RELEASE, request_path))
    if request['split'] != 'DEV_FIT' or request['gate_eligible']:
        raise ValueError('Expected the frozen exploratory DEV_FIT vocal panel')
    selection_path = 'outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json'
    selection = json.loads(read(C2_ROUND2_FREEZE, selection_path))
    registered = request['requested_comparisons']['round2_ablation']['controls']
    grids = {name: registered[claim] for name, claim in ABLATION_CLAIMS.items()}
    members = Counter(r['source_id'] for r in request['items'] if r['vocal_label'] == 'vocal')
    target = selection['selected_arm']
    arms = {target}.union(*grids.values())
    table = csv.DictReader(io.StringIO(read(pin, root + '/round_two_source_arm_metric.csv')))
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=table.fieldnames, lineterminator='\n')
    writer.writeheader()
    writer.writerows(r for r in table if r['scope'] == 'vocal_panel' and r['arm'] in arms
                     and r['metric'] in ('pq', 'mel_ssim', 'mmsnr'))
    files = {'mix.csv': stream.getvalue()}
    stem_jobs = {'full.csv': 'sc203-c3-v34-vocal-hc1-prompt32-r1', 'ablations.csv': 'sc203-c3-v34-vocal-ablations32-r1'}
    for name, job in stem_jobs.items():
        files[name] = read(pin, c3_score_directory(job) + '/vocal_sources.csv')
    for name in ('devfit32_tables_v34.py', 'matched_power_v34.py', 'e0_focus_v34.py'):
        files[name] = read(pin, 'src/lanes/c3/' + name)
    worker = 'vocal_mix_sources_v35.py'
    code = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    spec = dict(code_commit=code, worker_sha256=sha((SCRIPTS / worker).read_bytes()), freeze_commit=C2_ROUND2_FREEZE,
                mixture_release=[pin, root], vocal_release=dict(revision=pin, jobs=stem_jobs),
                selected_arm=target, selected_w=selection['selected_w'], draws=selection['draws'], seed=selection['seed'],
                members=dict(members), control_grids=grids)
    if adjustment:
        spec['analysis'] = 'pq-adjustment'
        folder, tables = 'vocal-pq-adjustment/', ['paired_adjustments.csv']
    else:
        folder, tables = 'vocal-mix-sources/', ['source_counts.csv', 'paired_songs.csv']
    result = folder + 'result.json'
    package_job(args, spec, files, [worker], 'main_vocal_mix_sources', [], 'DEV_FIT', result,
                [result, *(folder + table for table in tables)], gpu=False)


def round2_xband(args, *, panel=False):
    pin, source = operating_release(*args.operating_release)
    code = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    baseline = 'a984b754dca266ba3de8b162374bf0d2d71e4d9c'
    blend = '86c5e7ee047df24a8929167afbcd9d2ec99a7e58'

    def released(commit, path):
        return subprocess.check_output(['git', 'show', commit + ':' + path], cwd=ROOT, text=True)

    files = {}
    programs = ['xband_panel_contribution', 'xband_source_sensitivity', 'blend_extension_matched_pq', 'blend_grid_v34']
    if not panel:
        programs.extend(('xband_matched_error', 'xband_matched_blend', 'compare_focus_eq_v34'))
    for name in programs:
        path = 'scripts/lanes/c2/' + name + '.py'
        files[path] = released(code, path)
    for name in ('devfit32_tables_v34', 'e0_focus_v34', 'matched_power_v34'):
        path = 'src/lanes/c3/' + name + '.py'
        files[path] = released(pin, path)
    request_path = 'outputs/lanes/c2/requests/v34_e3_iad_devfit32_full.json'
    request = json.loads(released(C2_PROMPT_VOCAL_RELEASE, request_path))
    member_fields = ('row_id', 'source_id', 'split', 'types', 'hidden_clipping', 'vocal_label')
    files[request_path] = json.dumps(dict(split=request['split'], gate_eligible=request['gate_eligible'],
                                          items=[{k: row[k] for k in member_fields} for row in request['items']]))
    if panel:
        files['panel.csv'] = released(pin, source + '/round_two_source_arm_metric.csv')
        panel_counts = Counter((r['arm'], r['scope'], r['metric']) for r in csv.DictReader(io.StringIO(files['panel.csv']))
                               if r['complete'] == 'True' and r['value'] and r['n_variants'] == r['n_eligible'])
    else:
        grid = json.loads(released(blend, 'outputs/lanes/c4/requests/v34_post_full.json'))
        files['blend.json'] = json.dumps({k: grid[k] for k in ('split', 'gate_eligible', 'candidate_arms', 'blend_alpha')})
        files['eq.csv'] = released(baseline, 'outputs/lanes/c3/devfit32_v34/sc203-c3-v34-allarms-full32-r1/focus_eq_sources.csv')
    files['xband.csv'] = released(pin, source + '/round_two_xband_variants.csv')
    rows = list(csv.DictReader(io.StringIO(files['xband.csv'])))
    by_arm = {}
    for row in rows:
        by_arm.setdefault(row['arm'], []).append(row)
    full = json.loads(released(C2_PROMPT_VOCAL_RELEASE, 'outputs/lanes/c2/requests/v34_r2_prompt_vocal_devfit32_full.json'))
    plan = full['requested_comparisons']
    full_grid = plan['round2_ablation']['target_grid']
    e3_grid = [plan['reference']['per_strength'][arm] for arm in full_grid]
    selected = json.loads(released(C2_ROUND2_FREEZE, 'outputs/lanes/c2/jobs/c2-v34-r2-selection-focus-r1/collected/round2-selection/result.json'))

    def covered(arms, metrics):
        band_complete = all(len(by_arm.get(arm, [])) == 9 and all(r[m] for r in by_arm[arm] for m in metrics) for arm in arms)
        if not panel or not band_complete:
            return band_complete
        return all(panel_counts[arm, scope, m] == n for scope, n in [('FOCUS_union', 28), ('DEV_FIT32', 32)]
                   for arm in arms for m in metrics)

    metrics = ('pq', 'mel_ssim', 'mmsnr') if panel else ('pq', 'mel_ssim', 'mmsnr', 'attr.xband.cosine_abs_error_after')
    if not covered(full_grid + e3_grid, metrics):
        raise ValueError('The full candidate and E3 need their scored five-strength xband grids')
    target = full_grid[0].rsplit('_w', 1)[0]
    comparisons, unavailable = [], []
    for label, arms in [('e3', e3_grid), ('no_prompt', plan['round2_ablation']['controls']['H-C1']),
                        ('no_vocal', plan['round2_ablation']['controls']['H-C2'])]:
        if covered(arms, metrics):
            comparisons.append(dict(name='full_vs_' + label, target=target, control=arms[0].rsplit('_w', 1)[0],
                                    w=selected['selected_w'], visqol=not panel and covered(full_grid + arms, ('visqol',))))
        else:
            unavailable.append(label)
    spec = dict(code_commit=code, score_commit=pin, score_output=source, freeze_commit=C2_ROUND2_FREEZE,
                comparisons=comparisons, unavailable_controls=unavailable)
    if panel:
        folder, entry = 'round2-xband-panel', 'main_round2_xband_panel'
    else:
        folder, entry = 'round2-xband', 'main_round2_xband'
        spec.update(baseline_commit=baseline, blend_commit=blend)
        for label, arms, w in [('full', full_grid, selected['selected_w']),
                               ('e3', e3_grid, int(plan['operating_point']['frozen_reference'].rsplit('_w', 1)[1]) / 1000)]:
            comparisons.append(dict(name=label + '_vs_blend16', target=arms[0].rsplit('_w', 1)[0], control='blend',
                                    w=w, visqol=covered(arms, ('visqol',))))
    output = folder + '/result.json'
    collect = [output] + [folder + '/' + c['name'] + '.csv' for c in comparisons]
    package_job(args, spec, files, ['round2_xband_worker.py'], entry, [], 'DEV_FIT', output, collect, gpu=False)


def add_separator_runtime(spec, mounts, workers):
    pin_path = 'ddc0f72a61a2cb8a05534eb97afb392c5a61f7da:src/lanes/c4/eval/separator_pins.json'
    c4 = json.loads(subprocess.check_output(['git', 'show', pin_path], cwd=ROOT))
    pins = dict(c4['analysis_wheels'])
    pins['submitit'] = next(w for w in c4['wheels']['files'] if w['package'] == 'submitit')
    spec['separator'] = pins
    workers.append('vocal_runtime_worker.py')
    mounts.append('lquangnhtt/sc203-v25-t6-vocals-train198-r1')
    return c4['dataset_sources']


def train_adapter(args):
    base = JOBS / 'c2-iad-e3-r1'
    files, spec = bundle_files(base)
    spec['code_commit'] = subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip()
    spec['recipe']['session_seconds'] = min(spec['recipe']['session_seconds'], args.timeout - 180)
    mounts = read_json(base/'kernel-metadata.json')['kernel_sources']
    workers = ['k0_wheel_runtime.py', 'gpu_preflight.py', 'iad_sonic_worker.py']
    datasets = []
    if args.task == 'train-round2':
        prompt, vocal = ROUND2_VARIANTS[args.variant]
        spec['round2_variant'] = args.variant
        spec['recipe'].update(x_source='x', prompt_mode=prompt, vocal_mode=vocal)
        smoke = read_json(JOBS/'c2-v34-round2-smoke-r1/collected/iad-round2-smoke/result.json')
        match, = [v for v in smoke['variants'] if (v['prompt_mode'], v['vocal_mode']) == (prompt, vocal)]
        spec['trainable_parameters'] = match['trainable_parameters']
        if vocal == 'stem':
            datasets = add_separator_runtime(spec, mounts, workers)
    else:
        spec['recipe']['x_source'] = 's_reencode'
        spec['smoke_steps'] = 2
        observed = read_json(base/'collected/iad-train/result.json')
        spec['trainable_parameters'] = observed['architecture']['trainable_parameters']
    if args.resume_job:
        previous = JOBS / args.resume_job
        result = read_json(previous/'collected/iad-train/result.json')
        _, previous_spec = read_spec((previous/'run.py').read_text())
        if (result['status'] != 'RESUME_REQUIRED' or result.get('x_source') != spec['recipe']['x_source']
                or result['step'] >= spec['recipe']['steps']
                or previous_spec.get('separator') != spec.get('separator')
                or {k:v for k,v in previous_spec['recipe'].items() if k != 'session_seconds'}
                != {k:v for k,v in spec['recipe'].items() if k != 'session_seconds'}
                or previous_spec['c3_data'] != spec['c3_data']):
            raise ValueError('Expected a partial run with the same conditioning, training recipe and release')
        spec['code_commit'] = previous_spec['code_commit']
        spec['resume'] = dict(kernel_ref=previous_spec['kernel_ref'], checkpoint_sha256=result['checkpoint_sha256'])
        mounts.append(previous_spec['kernel_ref'])
    pinned_control_code(files, spec['code_commit'])
    result = 'iad-train/result.json'
    collect = [result,'iad-train/control_smoke.json','iad-train/failure.json','iad-train/recipe.json']
    package_job(args, spec, files, workers, 'main_sonic', mounts, 'POOL_TRAIN', result, collect, datasets=datasets)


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
        datasets = add_separator_runtime(spec, mounts, workers)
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
    workers = ['k0_wheel_runtime.py', 'gpu_preflight.py', 'render_segments.py', 'iad_render_worker.py']
    datasets = []
    first_shard = 2
    if args.x_source == 's_reencode' and not args.training_job:
        raise ValueError('An actual completed IAD-S checkpoint is required')
    if args.x_source != 'x' or args.training_job:
        first_shard = 1
        spec['code_commit'] = subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip()
        spec['conditioning'] = {'x_source': args.x_source, 'shuffle_seed': 20333}
        mounts.append(first_latent['kernel_ref'])
        if args.training_job:
            trained = JOBS / args.training_job
            result = read_json(trained/'collected/iad-train/result.json')
            _, training_spec = read_spec((trained/'run.py').read_text())
            trained_on = 'x' if args.x_source == 'shuffled' else args.x_source
            if (result['status'] != 'COMPLETE' or result['step'] != spec['training']['steps']
                    or result.get('x_source', 'x') != trained_on or result['sources'] != 147
                    or result['no_x'] or result['latent_source'] != 'sonic'
                    or training_spec['c3_data'] != spec['training']['c3_data']):
                raise ValueError('Training checkpoint differs from the requested condition, cohort or budget')
            variant = training_spec.get('round2_variant')
            if variant:
                arch = result['architecture']
                if (variant not in ROUND2_VARIANTS
                        or (arch.get('prompt_mode'), arch.get('vocal_mode')) != ROUND2_VARIANTS[variant]
                        or arch['trainable_parameters'] != training_spec['trainable_parameters']):
                    raise ValueError('The trained prompt/vocal branches differ from the selected variant')
                spec['round2_variant'] = variant
                if arch['vocal_mode'] == 'stem':
                    datasets = add_separator_runtime(spec, mounts, workers)
                    if spec['separator'] != training_spec['separator']:
                        raise ValueError('The render and training separator pins differ')
            spec['training'].update(kernel_ref=training_spec['kernel_ref'], checkpoint_sha256=result['checkpoint_sha256'])
            mounts[1] = training_spec['kernel_ref']
            if variant or trained_on == 's_reencode':
                spec['code_commit'] = training_spec['code_commit']
        pinned_control_code(files, spec['code_commit'])
    segments = []
    condition_name = '-'.join(filter(None, [spec.get('round2_variant'), args.x_source]))
    for shard in range(first_shard, 9):
        index = (shard - 1) * 28
        segments.append(dict(name=f'iad-{condition_name}-p{shard:03d}', row_start=index, row_ids=ids[index:index+28],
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
                or prior_spec.get('separator') != spec.get('separator')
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
    package_job(args, spec, files, workers, 'main_render', mounts, 'DEV_FIT', result, collect, datasets=datasets)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('job_id')
    parser.add_argument('--account', required=True)
    parser.add_argument('--timeout', type=int, default=10800)
    parser.add_argument('--claim-id')
    parser.add_argument('--resume-job')
    parser.add_argument('--task', choices=('render','train-s','train-round2','round2-smoke','feature-smoke',
                                          'w0-reference','round2-probes','round2-selection','round2-reference','round2-source-pairs',
                                          'round2-xband','round2-xband-panel','round2-stem','round2-vocal-mix-sources',
                                          'round2-vocal-pq-adjustment','round2-pq-support',*QUALITY_TASKS,'round2-gates'), default='render')
    parser.add_argument('--variant', choices=ROUND2_VARIANTS)
    parser.add_argument('--control', choices=(*ABLATION_CLAIMS, 'e3', 'both'),
                        help='Source-paired reference for the frozen prompt-vocal operating point')
    parser.add_argument('--stem-release', action='append', nargs=2, metavar=('C3_REVISION', 'C3_JOB'),
                        help='C3 commit or blob:<full Git ID> of its released distances.jsonl (repeat for separate batches)')
    parser.add_argument('--x-source', choices=('x','s_reencode','shuffled'), default='x')
    parser.add_argument('--training-job')
    parser.add_argument('--probe-jobs', nargs=3, metavar=('FULL', 'NO_PROMPT', 'NO_VOCAL'),
                        help='Completed training job IDs for the paired round-two TRAIN probe comparison')
    parser.add_argument('--operating-release', nargs=2, metavar=('C3_REVISION', 'C3_JOB'),
                        help='C3 revision and DEV_FIT score directory for the requested analysis')
    parser.add_argument('--fast-release', nargs=2, metavar=('C3_REVISION', 'C3_JOB'),
                        help='Previously scored control PQ and fast metrics for a ViSQOL-only source release')
    parser.add_argument('--xband-release', nargs=2, metavar=('C3_REVISION', 'C3_JOB'),
                        help='Separate C3 release of the xband variants used alongside the panel source scores')
    parser.add_argument('--render-devices',type=int,choices=(1,2),default=1)
    args = parser.parse_args()
    if args.fast_release and args.task != 'round2-quality':
        parser.error('Use --fast-release with round2-quality and an early per-source ViSQOL release')
    if args.xband_release and args.task not in ('round2-quality', 'round2-xband-quality'):
        parser.error('Use --xband-release with a round-two xband quality comparison')
    if args.claim_id is None:
        args.claim_id = dict(ABLATION_CLAIMS, e3='H-C1', both='H-C1/H-C2').get(args.control, 'C1b')
        if args.task in (*QUALITY_TASKS, 'round2-pq-support'):
            args.claim_id = 'H-C1/H-C2'
        elif args.task == 'round2-gates':
            args.claim_id = 'H-C1'
    if not args.job_id.startswith('c2-v34-') or Path(args.job_id).name != args.job_id:
        parser.error('Expected a C2 v34 job ID')
    if (args.task == 'train-round2') != bool(args.variant):
        parser.error('Choose one --variant for --task train-round2')
    if (args.task in ('round2-source-pairs', 'round2-stem')) != bool(args.control):
        parser.error('Choose one --control for round2-source-pairs or round2-stem')
    if args.control == 'both' and args.task != 'round2-stem':
        parser.error('Use --control both with the joint round2-stem comparison')
    if (args.task == 'round2-stem') != bool(args.stem_release):
        parser.error('Supply C3 stem distances with --stem-release for round2-stem')
    if (args.task == 'round2-probes') != bool(args.probe_jobs):
        parser.error('Use --probe-jobs FULL NO_PROMPT NO_VOCAL with --task round2-probes')
    if (args.task in ('round2-selection', 'round2-reference', 'round2-source-pairs', 'round2-stem',
                      'round2-xband', 'round2-xband-panel', 'round2-vocal-mix-sources',
                      'round2-vocal-pq-adjustment', 'round2-pq-support', *QUALITY_TASKS)) != bool(args.operating_release):
        parser.error('Supply --operating-release C3_REVISION C3_JOB for a round-two operating table analysis')
    if args.task in ('train-s', 'train-round2'):
        if args.timeout <= 360:
            parser.error('Allow time for a training checkpoint and output finalization')
        train_adapter(args)
    elif args.task in ('round2-smoke','feature-smoke'):
        round2_smoke(args)
    elif args.task == 'w0-reference':
        w0_reference(args)
    elif args.task == 'round2-probes':
        round2_probes(args)
    elif args.task == 'round2-gates':
        round2_gate_response(args)
    elif args.task == 'round2-selection':
        round2_selection(args)
    elif args.task in ('round2-vocal-mix-sources', 'round2-vocal-pq-adjustment'):
        round2_vocal_mix_sources(args, adjustment=args.task == 'round2-vocal-pq-adjustment')
    elif args.task in ('round2-reference', 'round2-source-pairs', 'round2-stem', 'round2-pq-support', *QUALITY_TASKS):
        round2_reference(args, control=args.control, stem_releases=args.stem_release,
                         quality=args.task in QUALITY_TASKS, xband_only=args.task == 'round2-xband-quality',
                         off_only=args.task == 'round2-off-quality')
    elif args.task in ('round2-xband', 'round2-xband-panel'):
        round2_xband(args, panel=args.task == 'round2-xband-panel')
    else:
        expand_render(args)
