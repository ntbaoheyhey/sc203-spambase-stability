"""Build K7b only after pinned prerequisites; no local waveform/model execution."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import zlib
sys.path.insert(0, 'scripts/v25')
from prepare_t0 import unpack
from prepare_ear_pair import verified
from k7_latent_adapter import generator_source


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--scale-part', type=int, choices=range(3))
    parser.add_argument('--stage-attempt', type=int, choices=[1,2,3], default=1)
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp = Path('outputs/v26/cohorts/k7_train64.json'); cohort = json.loads(cp.read_text())
    assert cohort['item'] == 'k7' and cohort['recruitment_owner'] == 'lquangnhtt'
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(cp)]) == cp.read_bytes()
    inputs = [cp, Path('docs/v26/prereg/K7.md'), Path('docs/v26/prereg/K7_LATENT_IMPLEMENTATION.md')]
    from k7_prerequisites import scale_prerequisite
    scale_inputs, scale_binding = scale_prerequisite()
    inputs.extend(scale_inputs)
    plan = None; gate = None; ids = cohort['pilot_source_ids']
    if args.scale_part is not None:
        from k7_scale_plan import scale_plan
        gate, gm, gr = verified('v26-k7-latent-aggregate-pilot-r1', 'latent-aggregate/result.json')
        assert gr['cohort_sha256'] == sha(cp)
        plan = scale_plan(cohort, gr, args.scale_part); ids = plan['source_ids']
        sp, sm, sr = verified('v26-k7-scale-plan-tests-r1', 'scale-plan-tests/result.json')
        assert sr['all_pass'] and sr['tests'] == 8
        assert sha('scripts/v28/k7_scale_plan.py') == sm['source_hashes']['k7_scale_plan.py']
        inputs.extend([gate, sp, Path('docs/v26/prereg/K7_SCALE_IMPLEMENTATION.md')])
    prerequisites = [scale_binding]
    for job, relative, status in [
        ('v26-k1plus-aggregate-pilot-r1', 'pilot-aggregate/result.json', 'COMPLETE_FRESH_PILOT_AGGREGATE'),
        ('v26-k1plus-score-long-proxy-r1', 'long-score/result.json', 'COMPLETE_K1PLUS_LONG_PROXY_DIAGNOSTICS'),
        ('v26-k7-inference-pilot-r1', 'stitch-inference/result.json', 'COMPLETE_K7_WAVEFORM_PILOT_INFERENCE')]:
        p, m, r = verified(job, relative)
        assert r['status'] == status and r['n_sources'] == 16
        cohort_pin = cp if job.startswith('v26-k7-') else Path('outputs/v26/cohorts/k1plus_train64.json')
        assert r['cohort_sha256'] == sha(cohort_pin)
        if job.startswith('v26-k7-'):
            assert r['source_ids'] == cohort['pilot_source_ids']
            assert len(r['identity_checks']) == 2 and all(q['all_pass'] for q in r['identity_checks'])
        inputs.append(p); prerequisites.append(dict(ref=m['kernel_ref'], sha256=sha(p), status=r['status']))
    fp, fm, fr = verified('v26-k7-latent-tests-r1', 'latent-tests/result.json')
    assert fr['status'] == 'COMPLETE_K7_LATENT_FIXTURES' and fr['all_pass'] and fr['tests'] == 10
    assert not fr['project_audio_accessed'] and not fr['model_weights_loaded']
    assert sha('scripts/v28/k7_latent_adapter.py') == fm['source_hashes']['k7_latent_adapter.py']
    assert sha('tests/v28/test_k7_latent_adapter.py') == fm['source_hashes']['test_k7_latent_adapter.py']
    stage_name = f'v26-k7-stage-scale-p{args.scale_part}-r1' if plan else f'v26-k7-stage-long-proxy-r{args.stage_attempt}'
    stage, sm, sr = verified(stage_name, 'fresh-stage/result.json')
    assert sr['status'] == 'COMPLETE_FRESH_TRAIN_STAGING'
    assert sr['phase'] == ('scale_proxy' if plan else 'long_proxy')
    if plan: assert sr['scale_part'] == args.scale_part
    if plan:
        stage_proof = Path(f'outputs/v29/provenance/k7_stage_scale_p{args.scale_part}_verified.json')
        audit = json.loads(stage_proof.read_text())
        assert audit['status'] == 'VERIFIED_K7_SCALE_STAGE' and audit['result_sha256'] == sha(stage)
        assert audit['all_expected_whole_file_hashes_match']
        inputs.append(stage_proof)
    assert sr['item'] == 'k7' and sr['n_sources'] == 16 and sr['n_items'] == 48
    assert sr['cohort_sha256'] == sha(cp) and {r['source_id'] for r in sr['rows']} == set(ids)
    owner = sm['account']
    assert owner in ['lquangnhtt', 'aajayagh', 'tietietie']
    if owner != cohort['recruitment_owner']:
        assert sr['native_clean_restage']['all_clean_hashes_match']
        assert sr['native_clean_restage']['source_count'] == 16
    runtime, rm, rr = verified('k0-stage-'+owner+'-r1', 'k0-stage/result.json')
    assert rr['status'] == 'COMPLETE_K0_STAGING' and sm['account'] == rm['account'] == owner
    for pin in fm['outputs']+sm['outputs']: assert sha(pin['path']) == pin['sha256']
    inputs.extend([fp, stage, runtime])
    origin = Path('outputs/v25/jobs/v26-k1plus-inference-pilot-r1/run.py'); prior = unpack(origin)
    files = {n: s for n, s in prior['files'].items() if n != 'k1plus_inference_worker.py'}
    assert files['core.py'] == Path('src/v25/engine/core.py').read_text()
    assert generator_source(files['model.py']) == generator_source(
        Path('outputs/v25/provenance/upstream/official_model.py').read_text())
    for name in ['k7_latent_adapter.py', 'k7_latent_inference.py', 'k7_latent_worker.py']:
        files[name] = Path('scripts/v28', name).read_text()
    if plan: files['k7_scale_plan.py'] = Path('scripts/v28/k7_scale_plan.py').read_text()
    for name, source in files.items():
        if name.endswith('.py'): ast.parse(source, filename=name)
    job = f'v26-k7-latent-inference-scale-p{args.scale_part}-r1' if plan else 'v26-k7-latent-inference-pilot-r1'
    ref = owner+'/sc203-'+job
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    hashes = {n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()}
    spec = dict(job=job, kernel_ref=ref, account=owner, code_commit=commit, item='k7b',
        cohort=cohort, source_ids=ids, cohort_sha256=sha(cp),
        stage_sha256=sha(stage), runtime_sha256=sha(runtime), wheels=prior['spec']['wheels'],
        fixture_sha256=sha(fp), prerequisite_results=prerequisites, runtime_assets_only=True,
        source_hashes=hashes)
    if plan: spec.update(phase='scale', scale_part=args.scale_part, plan=plan,
                         pilot_gate=gr, pilot_gate_sha256=sha(gate))
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = re.sub(r'BLOB="[^"]+"', 'BLOB="'+blob+'"', origin.read_text()).replace(
        'from k1plus_inference_worker import main', 'from k7_latent_worker import main')
    assert 'from k7_latent_worker import main' in code
    ast.parse(code)
    metadata = dict(id=ref, title='SC203 '+job, code_file='run.py', language='python', kernel_type='script',
        is_private=True, enable_gpu=True, enable_internet=False, dataset_sources=[],
        kernel_sources=[sm['kernel_ref'], rm['kernel_ref']])
    manifest = dict(account=owner, kernel_ref=ref, code_commit=commit,
        inputs=[dict(ref=str(p), sha256=sha(p)) for p in inputs], source_hashes=hashes,
        script_sha256=hashlib.sha256(code.encode()).hexdigest(), outputs=[], start_utc=None, end_utc=None,
        gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None, timeout_s=7200, attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(), result_path='latent-inference/result.json',
        collect_roots=['latent-inference', 'runtime-lock.json'], source_ids=ids,
        phase='scale' if plan else 'pilot', runtime_assets_only=True)
    folder = Path('outputs/v25/jobs')/job; folder.mkdir(exist_ok=False); (folder/'run.py').write_text(code)
    for name, value in [('manifest.json', manifest), ('kernel-metadata.json', metadata)]:
        (folder/name).write_text(json.dumps(value, indent=2)+'\n')
    print(json.dumps(dict(job=job, sources=16, arms=2, submitted=False, local_numerical_execution=False)))


if __name__ == '__main__': main()
