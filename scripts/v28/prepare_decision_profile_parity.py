"""Package the one-source, same-owner v28a parity fixture; no local metric execution."""
import argparse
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
    parser=argparse.ArgumentParser()
    parser.add_argument('--reuse-scored-job')
    parser.add_argument('--embed-collected-score', action='store_true')
    parser.add_argument('--audit-only', action='store_true')
    parser.add_argument('--attempt',type=int,choices=[1,2,3,4],default=1)
    args=parser.parse_args()
    assert not args.embed_collected_score or args.reuse_scored_job
    if args.attempt==4:
        assert args.audit_only and args.embed_collected_score
        rejected=json.loads(Path('outputs/v25/jobs/v26-k1plus-decision-parity-r2/manifest.json').read_text())
        assert rejected['status']=='SUBMISSION_REJECTED'
        assert all(json.loads(Path(f'outputs/v25/jobs/v26-k1plus-decision-parity-r{i}/manifest.json').read_text())['status']=='ERROR' for i in [1,3])
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    name = 'v26-k1plus-score-pilot-p0-r1'
    prior = Path('outputs/v25/jobs')/name
    p, m, r = verified(name, 'paired-score/result.json')
    for pin in m['outputs']:
        assert sha(pin['path']) == pin['sha256']
    bundle = unpack(prior/'run.py')
    files, spec = bundle['files'], bundle['spec']
    assert spec['source_hashes'] == m['source_hashes']
    for filename, source in files.items():
        assert hashlib.sha256(source.encode()).hexdigest() == m['source_hashes'][filename]
    job = f'v26-k1plus-decision-parity-r{args.attempt}'
    ref = 'aajayagh/sc203-'+job
    for filename, path in [('paired_score_worker.py', 'scripts/v26/paired_score_worker.py'),
                           ('decision_profile_parity.py', 'scripts/v28/decision_profile_parity.py')]:
        files[filename] = Path(path).read_text()
    spec.update(job=job, kernel_ref=ref,
                code_commit=subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip(),
                scoring_profile='decision', decision_parity=True, entries=spec['entries'][:1],
                source_ids=[spec['entries'][0]['source_id']],
                parity_baseline=dict(kernel_ref=m['kernel_ref'], result_sha256=sha(p),
                                     source_hashes=m['source_hashes']),
                source_hashes={n: hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    spec['parity_audit_only']=args.audit_only
    reuse_path=None;reuse_ref=None
    if args.reuse_scored_job:
        assert args.attempt>1
        rf=Path('outputs/v25/jobs')/args.reuse_scored_job
        rm=json.loads((rf/'manifest.json').read_text())
        assert rm['status']=='ERROR' and rm['end_utc'] and rm['account']=='aajayagh'
        reuse_path=rf/'collected/paired-score/result.json'
        assert any(o['path']==str(reuse_path) and o['sha256']==sha(reuse_path) for o in rm['outputs'])
        rr=json.loads(reuse_path.read_text());assert rr['status']=='COMPLETE_FRESH_PAIRED_SCORE_PART'
        assert rr['source_ids']==spec['source_ids'] and rr['scoring_profile']=='decision'
        assert {k:v for k,v in rr['source_hashes'].items() if k!='decision_profile_parity.py'}=={
            k:v for k,v in spec['source_hashes'].items() if k!='decision_profile_parity.py'}
        reuse_ref=rm['kernel_ref'];spec['parity_scored']=dict(ref=reuse_ref,sha256=sha(reuse_path))
        if args.embed_collected_score:
            rejected=Path('outputs/v25/jobs/v26-k1plus-decision-parity-r2/manifest.json')
            rejected_manifest=json.loads(rejected.read_text())
            assert rejected_manifest['status']=='SUBMISSION_REJECTED'
            assert reuse_ref in rejected_manifest['failure_cause']['invalid_kernels']
            # Reuse the same owner's already-collected metadata through the existing
            # source bundle. No new upload service, dataset, or FAD transport route.
            payload={}
            available={o['path']:o['sha256'] for o in rm['outputs']}
            for rel in ['result.json',*[pin['path'] for pin in rr['files']]]:
                relative=Path(rel)
                assert not relative.is_absolute() and '..' not in relative.parts
                local=reuse_path.parent/relative
                assert available[str(local)]==sha(local)
                payload[rel]=local.read_bytes().decode('utf-8')
                assert payload[rel].encode('utf-8')==local.read_bytes()
            spec['parity_scored_payload']=payload
            spec['parity_scored']['reuse_route']='hash_bound_same_owner_source_bundle'
    for n,s in files.items():
        if n.endswith('.py'): ast.parse(s, filename=n)
    blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    old_code = (prior/'run.py').read_text()
    begin = old_code.index('BLOB="')+6
    end = old_code.index('"', begin)
    code = (old_code[:begin]+blob+old_code[end:]).replace(
        'from paired_score_worker import main', 'from decision_profile_parity import main')
    if reuse_path:
        code=code.replace('    from stage_metric_cache import main as stage\n    stage(b["spec"])\n','')
        if args.audit_only:
            code=code.replace('    from offline_bootstrap_worker import main as bootstrap\n    bootstrap(b["spec"]["offline_bootstrap"])\n','')
    ast.parse(code)
    assert len(code.encode()) < 1_000_000
    metadata = json.loads((prior/'kernel-metadata.json').read_text())
    metadata.update(id=ref,title='SC203 '+job)
    metadata['kernel_sources'].append(m['kernel_ref'])
    if reuse_ref:metadata['kernel_sources']=[m['kernel_ref']]+([] if args.embed_collected_score else [reuse_ref])
    assert metadata['is_private'] and not metadata['enable_gpu']
    inputs = [p, prior/'run.py', Path('docs/v28/REQUEST_v28a.md'), Path('docs/v28/DECISIONS.md'),
              Path('docs/v26/prereg/K1plus.md'), Path('scripts/v26/paired_score_worker.py'),
              Path('scripts/v28/decision_profile_parity.py')]
    if reuse_path:inputs.append(reuse_path)
    if args.embed_collected_score:
        inputs.extend(reuse_path.parent/rel for rel in spec['parity_scored_payload'] if rel!='result.json')
        inputs.append(rejected)
    manifest = dict(account='aajayagh',kernel_ref=ref,code_commit=spec['code_commit'],
                    inputs=[dict(ref=str(x),sha256=sha(x)) for x in inputs],
                    source_hashes=spec['source_hashes'],script_sha256=hashlib.sha256(code.encode()).hexdigest(),
                    outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
                    status='PREPARED',failure_cause=None,timeout_s=43200,attempt=args.attempt,
                    created_utc=datetime.now(timezone.utc).isoformat(),
                    result_path='decision-parity/result.json',
                    collect_roots=['decision-parity','paired-score','runtime-lock.json'],
                    source_ids=spec['source_ids'],phase='v28a_single_source_parity')
    if args.attempt==4:
        manifest.update(logical_execution_attempt=3,platform_rejected_attempts=[2],
                        purpose='Final exact-comparison audit of the same stored fixture; no tolerance change or metric recomputation')
    folder = Path('outputs/v25/jobs')/job; folder.mkdir(exist_ok=False)
    (folder/'run.py').write_text(code)
    for n,value in [('manifest.json',manifest),('kernel-metadata.json',metadata)]:
        (folder/n).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=job,source_ids=spec['source_ids'],submitted=False)))


if __name__ == '__main__': main()
