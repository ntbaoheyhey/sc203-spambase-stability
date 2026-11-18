"""Build the separately preregistered cost probe; packaging and hashes only."""
import ast
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zlib


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--retry-dependency', action='store_true')
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    proof_path = Path('outputs/v29/provenance') / ('audiosr_dependency_remedy_verified.json'
        if args.retry_dependency else 'audiosr_environment_verified.json')
    proof = read(proof_path)
    expected_status = 'PASS_CPU_CONFIG_IMPORT_ONLY' if args.retry_dependency else 'PASS_CPU_IMPORT_ONLY'
    assert proof['status'] == expected_status and not proof['gpu_fit_or_cost_measured']
    env_folder = Path('outputs/v25/jobs') / proof['job']
    env_manifest = read(env_folder / 'manifest.json')
    env_result = env_folder / 'collected/audiosr-env/result.json'
    assert env_manifest['status'] == 'COMPLETE' and env_manifest['end_utc']
    assert sha(env_result) == proof['result_sha256']
    for pin in env_manifest['outputs']:
        assert sha(pin['path']) == pin['sha256']
    cohort_path = Path('outputs/v26/cohorts/k1plus_train64.json')
    cohort = read(cohort_path)
    stage_folder = Path('outputs/v25/jobs/v26-k1plus-stage-pilot-r1')
    stage_manifest = read(stage_folder / 'manifest.json')
    stage_path = stage_folder / 'collected' / stage_manifest['result_path']
    assert any(p['path'] == str(stage_path) and p['sha256'] == sha(stage_path) for p in stage_manifest['outputs'])
    item = read(stage_path)['rows'][0]
    assert item['source_id'] == cohort['source_ids'][0] == '1430325'
    assert item['id'] == cohort['rows'][0]['id'] == '1430325_deg3'
    assert item['official_split'] == 'train'
    cards_path = Path('outputs/v29/provenance/generality_model_cards.json')
    card = read(cards_path)['models']['haoheliu/audiosr_basic']
    weight = card['weights'][0]
    assert card['card_metadata']['license'] == 'apache-2.0' and weight['rfilename'] == 'pytorch_model.bin'
    checkpoint = dict(repo='haoheliu/audiosr_basic', revision=card['revision'],
                      sha256=weight['lfs']['sha256'], bytes=weight['lfs']['size'])
    upstream = Path('.qa/v29/audiosr-source') / ('versatile_audio_super_resolution-' + proof['source_commit'])
    upstream_hashes = {str(p.relative_to(upstream)): sha(p) for p in sorted((upstream / 'audiosr').rglob('*')) if p.is_file()}
    assert upstream_hashes['audiosr/pipeline.py'] == '3855f85aef12f66645d6c18bc6222495a4e3d05abad92653e1aac83584db8774'
    inputs = [proof_path, env_result, cohort_path, stage_path, cards_path,
        Path('docs/v26/prereg/AUDIOSR_COST_PROBE.md'), Path('docs/v26/prereg/AUDIOSR_FEASIBILITY.md'),
        Path('outputs/v29/provenance/audiosr_environment_assets.json')]
    files = {}
    for name in ['audiosr_cost_worker.py', 'audiosr_cost_model.py', 'runlog.py']:
        path = Path('src/v25/engine/runlog.py') if name == 'runlog.py' else Path('scripts/v29') / name
        inputs.append(path)
        files[name] = path.read_text(); ast.parse(files[name])
    hashes = {name: hashlib.sha256(value.encode()).hexdigest() for name, value in files.items()}
    settings = dict(dtype='float32', device='cuda:0', seed=42, ddim_steps=50, guidance_scale=3.5,
        ddim_eta=1.0, n_gen=1, use_plms=False, chunk_seconds=15, overlap_seconds=2,
        autocast=False, tf32=False, matmul_precision='highest', cpu_threads=2,
        cost_gate=dict(first_chunk_wall_s_max=180, peak_reserved_bytes_max=14 * 1024**3))
    attempt = 2 if args.retry_dependency else 1
    job = f'v26-generality-audiosr-cost-r{attempt}'; owner = 'mnhcutephoomaique'; ref = owner + '/sc203-' + job
    code_commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    spec = dict(job=job, account=owner, kernel_ref=ref, code_commit=code_commit,
        source=item, dataset_revision=cohort['dataset_revision'],
        source_commit=proof['source_commit'], upstream_file_hashes=upstream_hashes,
        environment_result_sha256=proof['result_sha256'], environment_archive=proof['environment_archive'],
        requirements_lock_sha256=proof['requirements_lock_sha256'], checkpoint=checkpoint,
        settings=settings, source_hashes=hashes)
    if args.retry_dependency:
        import sys
        sys.path[:0] = ['scripts/v25', 'scripts/v24']
        from prepare_t0 import unpack
        previous = Path('outputs/v25/jobs/v26-generality-audiosr-cost-r1')
        failed = read(previous / 'manifest.json')
        assert failed['status'] == 'ERROR' and failed['end_utc']
        failure = Path('outputs/v29/provenance/v26-generality-audiosr-cost-r1_verified.json')
        assert read(failure)['status'] == 'VERIFIED_INFRASTRUCTURE_FAILURE'
        old = unpack(previous / 'run.py')
        for key in ['source', 'dataset_revision', 'source_commit', 'upstream_file_hashes', 'checkpoint', 'settings', 'source_hashes']:
            assert spec[key] == old['spec'][key], key
        assert files == old['files'], 'Keep the entire cost worker bundle unchanged'
        inputs.extend([failure, Path('docs/v29/AUDIOSR_DEPENDENCY_REMEDY.md')])
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = ('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="' + blob + '"\n'
        'if __name__=="__main__":\n'
        '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():Path(n).write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n'
        '    from audiosr_cost_worker import main\n    main(b["spec"])\n')
    ast.parse(code)
    folder = Path('outputs/v25/jobs') / job; folder.mkdir(exist_ok=False)
    (folder / 'run.py').write_text(code)
    metadata = dict(id=ref, title='SC203 ' + job, code_file='run.py', language='python', kernel_type='script',
        is_private=True, enable_gpu=True, enable_internet=True, dataset_sources=[],
        kernel_sources=[env_manifest['kernel_ref']])
    manifest = dict(account=owner, kernel_ref=ref,
        code_commit=code_commit,
        inputs=[dict(ref=str(p), sha256=sha(p)) for p in inputs], source_hashes=hashes,
        script_sha256=sha(folder / 'run.py'), outputs=[], start_utc=None, end_utc=None,
        gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None, timeout_s=1800, attempt=attempt,
        created_utc=datetime.now(timezone.utc).isoformat(), result_path='audiosr-cost/result.json',
        collect_roots=['audiosr-cost'], source_ids=[item['source_id']], phase='generality_cost_probe',
        scientific_scope='one fixed TRAIN chunk; cost only; no quality metrics',
        model_calls_planned=1, new_test_compute=False, quality_experiment_authorized_by_probe=False)
    for name, value in [('kernel-metadata.json', metadata), ('manifest.json', manifest)]:
        (folder / name).write_text(json.dumps(value, indent=2) + '\n')
    print(json.dumps(dict(job=job, source=item['source_id'], upstream_files=len(upstream_hashes),
                         submitted=False, local_model_or_audio_compute=False)))


if __name__ == '__main__':
    main()
