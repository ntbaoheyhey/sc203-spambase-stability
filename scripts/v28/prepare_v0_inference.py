"""Bind the committed V0 diagnostic to staged TRAIN audio and pinned runtime assets."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zlib
sys.path[:0] = ['scripts/v25']
from prepare_t0 import unpack
from prepare_ear_pair import verified


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    cp = Path('outputs/v28/cohorts/v_train72.json')
    cohort = json.loads(cp.read_text())
    sp, sm, stage = verified('v28-v0-stage-diagnostic-r1', 'v-stage/result.json')
    assert stage['status'] == 'COMPLETE_V_DIAGNOSTIC_STAGING'
    assert stage['cohort_sha256'] == sha(cp) and stage['n_sources'] == 8
    ids = cohort['phase_source_ids']['diagnostic']
    assert len(ids) == len(set(ids)) == 8 and [r['source_id'] for r in stage['rows']] == ids
    runtime, rm, rr = verified('k0-stage-lquangnhtt-r1', 'k0-stage/result.json')
    fixture, fm, fr = verified('v28-v0-contract-tests-r1', 'v0-contract-tests/result.json')
    assert fr['all_pass'] and fr['tests'] == 8
    assert sha('scripts/v28/v0_contract.py') == fm['source_hashes']['v0_contract.py']
    env_path = Path('outputs/v25/jobs/t6-vocals-train198-r1/collected/v25-vocals/environment.json')
    env = json.loads(env_path.read_text())
    t6m = json.loads(env_path.parents[2].joinpath('manifest.json').read_text())
    assert t6m['status'] == 'COMPLETE'
    assert any(o['path'] == str(env_path) and o['sha256'] == sha(env_path) for o in t6m['outputs'])
    t5p = Path('outputs/v25/jobs/t5-assets-r2/run.py')
    t5 = unpack(t5p)
    assert t5['spec']['demucs_checkpoints'] == env['checkpoints']
    assert t5['files']['stems.py'] == Path('src/v25/toolkit/stems.py').read_text()
    analysis_receipt = Path('outputs/v25/provenance/analysis_wheels_lquangnhtt.json')
    analysis = json.loads(analysis_receipt.read_text())
    assert analysis['private_verified'] and not analysis['sharing_changes'] and not analysis['error']
    assert analysis['archive_sha256'] == t5['spec']['analysis_wheels']['archive_sha256']
    files = {'kaggle_runtime.py': t5['files']['kaggle_runtime.py']}
    for name, path in {
        'v0_inference_worker.py': 'scripts/v28/v0_inference_worker.py',
        'v0_contract.py': 'scripts/v28/v0_contract.py',
        'stems.py': 'src/v25/toolkit/stems.py',
        'runlog.py': 'src/v25/engine/runlog.py'}.items():
        files[name] = Path(path).read_text()
    for name, source in files.items(): ast.parse(source, filename=name)
    job = 'v28-v0-inference-diagnostic-r1'; owner = 'lquangnhtt'; ref = owner+'/sc203-'+job
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    spec = dict(job=job, account=owner, kernel_ref=ref, code_commit=commit,
        phase='diagnostic', source_ids=ids, cohort_sha256=sha(cp), stage_sha256=sha(sp),
        runtime_sha256=sha(runtime), wheels=t5['spec']['wheels'],
        analysis_wheels=t5['spec']['analysis_wheels'], demucs_checkpoints=env['checkpoints'],
        separator_settings=env['settings'], vae_assets=[a for a in rr['assets'] if a['path'].startswith('runtime/vae/vae/')],
        source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n, s in files.items()})
    assert len(spec['vae_assets']) == 2
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files, spec=spec)).encode(), 9)).decode()
    code = ('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
        'if __name__=="__main__":\n'
        '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
        '    for n,s in b["files"].items():Path(n).write_text(s)\n'
        '    sys.path.insert(0,str(Path.cwd()))\n'
        '    from v0_inference_worker import main\n    main(b["spec"])\n')
    ast.parse(code)
    folder = Path('outputs/v25/jobs')/job; folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(code)
    preregs = [Path('docs/v28/prereg')/n for n in ['V0_DIAGNOSTIC.md', 'V0_SCORING_IMPLEMENTATION.md', 'V0_INFERENCE_IMPLEMENTATION.md']]
    inputs = [cp, sp, runtime, fixture, env_path, t5p, analysis_receipt, *preregs,
        Path('outputs/v28/provenance/demucs_weights_permission.json')]
    for p in [cp, *preregs]:
        assert subprocess.check_output(['git', 'show', 'HEAD:'+str(p)]) == p.read_bytes()
    metadata = dict(id=ref, title='SC203 '+job, code_file='run.py', language='python',
        kernel_type='script', is_private=True, enable_gpu=True, enable_internet=False,
        dataset_sources=[analysis['ref']], kernel_sources=[sm['kernel_ref'], rm['kernel_ref'], t6m['kernel_ref']])
    manifest = dict(account=owner, kernel_ref=ref, code_commit=commit,
        inputs=[dict(ref=str(p), sha256=sha(p)) for p in inputs], source_hashes=spec['source_hashes'],
        script_sha256=sha(folder/'run.py'), outputs=[], start_utc=None, end_utc=None,
        gpu_hours=0, cpu_hours=0, status='PREPARED', failure_cause=None, timeout_s=7200,
        attempt=1, created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='v0-inference/result.json', collect_roots=['v0-inference', 'runtime-lock.json'],
        source_ids=ids, phase='diagnostic', runtime_assets_only=True,
        scientific_split='train', separator_weights_permission='scientific use; not MIT weights')
    for name, value in [('kernel-metadata.json', metadata), ('manifest.json', manifest)]:
        (folder/name).write_text(json.dumps(value, indent=2)+'\n')
    print(json.dumps(dict(job=job, sources=8, submitted=False, local_scientific_compute=False)))


if __name__ == '__main__':
    main()
