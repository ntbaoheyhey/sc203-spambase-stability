"""Build K7b only after pinned prerequisites; no local waveform/model execution."""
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
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp = Path('outputs/v26/cohorts/k7_train64.json'); cohort = json.loads(cp.read_text())
    assert cohort['item'] == 'k7' and cohort['recruitment_owner'] == 'lquangnhtt'
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(cp)]) == cp.read_bytes()
    inputs = [cp, Path('docs/v26/prereg/K7.md'), Path('docs/v26/prereg/K7_LATENT_IMPLEMENTATION.md')]
    prerequisites = []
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
    stage, sm, sr = verified('v26-k7-stage-long-proxy-r1', 'fresh-stage/result.json')
    assert sr['status'] == 'COMPLETE_FRESH_TRAIN_STAGING' and sr['phase'] == 'long_proxy'
    assert sr['item'] == 'k7' and sr['n_sources'] == 16 and sr['n_items'] == 48
    assert sr['cohort_sha256'] == sha(cp) and {r['source_id'] for r in sr['rows']} == set(cohort['pilot_source_ids'])
    runtime, rm, rr = verified('k0-stage-lquangnhtt-r1', 'k0-stage/result.json')
    assert rr['status'] == 'COMPLETE_K0_STAGING' and sm['account'] == rm['account'] == 'lquangnhtt'
    for pin in fm['outputs']+sm['outputs']: assert sha(pin['path']) == pin['sha256']
    inputs.extend([fp, stage, runtime])
    origin = Path('outputs/v25/jobs/v26-k1plus-inference-pilot-r1/run.py'); prior = unpack(origin)
    files = {n: s for n, s in prior['files'].items() if n != 'k1plus_inference_worker.py'}
    assert files['core.py'] == Path('src/v25/engine/core.py').read_text()
    assert generator_source(files['model.py']) == generator_source(
        Path('outputs/v25/provenance/upstream/official_model.py').read_text())
    for name in ['k7_latent_adapter.py', 'k7_latent_inference.py', 'k7_latent_worker.py']:
        files[name] = Path('scripts/v28', name).read_text()
    for name, source in files.items():
        if name.endswith('.py'): ast.parse(source, filename=name)
    owner = 'lquangnhtt'; job = 'v26-k7-latent-inference-pilot-r1'; ref = owner+'/sc203-'+job
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    hashes = {n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()}
    spec = dict(job=job, kernel_ref=ref, account=owner, code_commit=commit, item='k7b',
        cohort=cohort, source_ids=cohort['pilot_source_ids'], cohort_sha256=sha(cp),
        stage_sha256=sha(stage), runtime_sha256=sha(runtime), wheels=prior['spec']['wheels'],
        fixture_sha256=sha(fp), prerequisite_results=prerequisites, runtime_assets_only=True,
        source_hashes=hashes)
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
        collect_roots=['latent-inference', 'runtime-lock.json'], source_ids=cohort['pilot_source_ids'],
        phase='pilot', runtime_assets_only=True)
    folder = Path('outputs/v25/jobs')/job; folder.mkdir(exist_ok=False); (folder/'run.py').write_text(code)
    for name, value in [('manifest.json', manifest), ('kernel-metadata.json', metadata)]:
        (folder/name).write_text(json.dumps(value, indent=2)+'\n')
    print(json.dumps(dict(job=job, sources=16, arms=2, submitted=False, local_numerical_execution=False)))


if __name__ == '__main__': main()
