"""Prepare byte-preserving same-owner mounts after the recorded HTTP400."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import zlib

sys.path[:0] = ['scripts/v25', 'scripts/v26', 'scripts/v28']
from prepare_scale_analysis import package, verified


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def prefix_for(latent):
    return 'v26-k7-latent' if latent else 'v26-k7'


def bundle_route(latent, parts):
    """Require four independently checked bundles, preserving original order."""
    prefix = prefix_for(latent); pins, inputs, all_parts = [], [], []
    for block in range(4):
        job = f'{prefix}-aggregate-bundle-b{block}-r2'
        rp, manifest, result = verified(job, 'k7-score-bundle/result.json')
        proof_path = Path('outputs/v29/provenance/k7_bundles') / (job + '.json')
        proof = read(proof_path)
        assert proof['status'] == 'VERIFIED_K7_SAME_OWNER_SCORE_BUNDLE'
        assert proof['result_sha256'] == sha(rp)
        expected = parts[16*block:16*(block+1)]
        assert [{k: row[k] for k in expected[0]} for row in result['parts']] == expected
        assert manifest['account'] == parts[0]['ref'].split('/')[0]
        pins.append(dict(ref=manifest['kernel_ref'], sha256=sha(rp), source_ids=result['source_ids']))
        inputs.extend([rp, proof_path]); all_parts.extend(result['source_ids'])
    assert all_parts == [p['source_id'] for p in parts]
    return pins, inputs


def routed_aggregate(job, owner, files, spec, inputs, latent):
    pins, bundle_inputs = bundle_route(latent, spec['parts'])
    worker = Path('scripts/v29/k7_score_bundle.py')
    files = dict(files); files[worker.name] = worker.read_text()
    spec = dict(spec, score_bundles=pins, same_owner_mount_remedy=1)
    prepared = package(job, owner, files, spec,
                       [*inputs, *bundle_inputs, worker, Path('docs/v29/K7_MOUNT_REMEDY.md')],
                       'k7-owner-aggregate', [p['ref'] for p in pins])
    needle = '    from k7_owner_aggregate import main\n'
    assert prepared['code'].count(needle) == 1
    prepared['code'] = prepared['code'].replace(needle,
        '    from k7_score_bundle import verify_mounts\n'
        '    verify_mounts(b["spec"])\n' + needle)
    ast.parse(prepared['code'])
    prepared['manifest']['script_sha256'] = hashlib.sha256(prepared['code'].encode()).hexdigest()
    prepared['manifest']['same_owner_mount_remedy'] = 1
    return prepared


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--latent', action='store_true')
    parser.add_argument('--attempt', type=int, choices=[2], required=True)
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    ruling = Path('docs/v29/K7_MOUNT_REMEDY.md'); assert ruling.exists()
    prefix = prefix_for(args.latent)
    cp = Path('outputs/v26/cohorts/k7_train64.json'); cohort = read(cp)
    worker = Path('scripts/v29/k7_score_bundle.py'); ast.parse(worker.read_text())
    packages = []
    for block, phase in enumerate(['pilot', 'scale-p0', 'scale-p1', 'scale-p2']):
        job = f'{prefix}-aggregate-bundle-b{block}-r{args.attempt}'
        previous = Path('outputs/v25/jobs') / f'{prefix}-aggregate-bundle-b{block}-r1'
        if args.latent:
            old = read(previous / 'manifest.json')
            assert old['status'] in ['ERROR', 'SUPERSEDED_PRE_SUBMIT']
            if old['status'] == 'ERROR':
                assert old['end_utc'] and not old['outputs']
                assert "No module named 'k7_score_bundle'" in (previous / 'kernel.log').read_text()
        assert not (Path('outputs/v25/jobs') / job).exists(), 'Never overwrite/reprepare a bundle'
        ids = cohort['source_ids'][16*block:16*(block+1)]
        parts, inputs = [], [cp, worker, ruling]
        owners, bindings = set(), set(); source_hashes = None
        for part, sid in enumerate(ids):
            score = f'{prefix}-score-{phase}-p{part:02d}-r1'
            rp, manifest, result = verified(score, 'stitch-score/result.json')
            proof_path = Path('outputs/v29/provenance/k7_collections') / (score + '.json')
            proof = read(proof_path)
            assert proof['source_ids'] == result['source_ids'] == [sid]
            assert proof['result_sha256'] == sha(rp)
            assert result['status'] == 'COMPLETE_K7_PAIRED_SCORE_PART'
            assert result['cohort_sha256'] == sha(cp) and result['scoring_profile'] == 'decision'
            assert manifest['private_verified'] and manifest['end_utc']
            for entry in manifest['outputs']: assert sha(entry['path']) == entry['sha256']
            runtime = rp.parent / 'runtime.json'
            assert read(runtime)['source_hashes'] == manifest['source_hashes']
            if source_hashes is None: source_hashes = manifest['source_hashes']
            assert manifest['source_hashes'] == source_hashes
            owners.add(manifest['account']); bindings.add(result['evaluator_binding'])
            parts.append(dict(ref=manifest['kernel_ref'], sha256=sha(rp), source_id=sid,
                              arms=result['arms'], runtime_sha256=sha(runtime)))
            inputs.extend([rp, runtime, proof_path])
        assert len(owners) == len(bindings) == 1
        owner = next(iter(owners)); assert owner == 'tietietie'
        spec = dict(job=job, account=owner, kernel_ref=owner+'/sc203-'+job,
                    code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
                    source_ids=ids, cohort_sha256=sha(cp), evaluator_binding=next(iter(bindings)),
                    parts=parts, score_source_hashes=source_hashes, same_owner_mount_remedy=1)
        files = {worker.name: worker.read_text()}
        blob = base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
        code = ('import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
                'if __name__=="__main__":\n'
                '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
                '    for n,s in b["files"].items():Path(n).write_text(s)\n'
                '    sys.path.insert(0,str(Path.cwd()))\n'
                '    from k7_score_bundle import main\n    main(b["spec"])\n')
        ast.parse(code); assert len(code.encode()) < 1_000_000
        metadata = dict(id=spec['kernel_ref'], title='SC203 '+job, code_file='run.py', language='python',
                        kernel_type='script', is_private=True, enable_gpu=False, enable_internet=False,
                        dataset_sources=[], kernel_sources=[p['ref'] for p in parts])
        manifest = dict(account=owner, kernel_ref=spec['kernel_ref'], code_commit=spec['code_commit'],
            inputs=[dict(ref=str(p),sha256=sha(p)) for p in inputs],
            source_hashes={worker.name:sha(worker)}, script_sha256=hashlib.sha256(code.encode()).hexdigest(),
            outputs=[], start_utc=None, end_utc=None, gpu_hours=0, cpu_hours=0, status='PREPARED',
            failure_cause=None, timeout_s=43200, attempt=args.attempt if args.latent and block<3 else 1, created_utc=datetime.now(timezone.utc).isoformat(),
            result_path='k7-score-bundle/result.json', collect_roots=['k7-score-bundle'],
            source_ids=ids, phase='scale', same_owner_mount_remedy=1)
        packages.append((job,code,metadata,manifest))
    for job,code,metadata,manifest in packages:
        folder = Path('outputs/v25/jobs') / job; folder.mkdir(exist_ok=False)
        (folder/'run.py').write_text(code)
        for name,value in [('kernel-metadata.json',metadata),('manifest.json',manifest)]:
            (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(prepared=[p[0] for p in packages], numerical_execution=False, submitted=False)))


if __name__ == '__main__': main()
