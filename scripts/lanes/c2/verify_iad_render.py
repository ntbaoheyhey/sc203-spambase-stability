"""Check collected render metadata without downloading waveforms or checkpoints."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
from frozen_training import read_spec


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_records(spec, manifest, request, result, canonical):
    training = spec['training']
    expected_arms = [('C_ORACLE_ROUNDTRIP' if training['latent_source'] == 'oracle' and w == 0
                      else f"IAD_{training['latent_source'].upper()}_w{int(round(w*1000)):04d}")
                     for w in spec['strengths']]
    if (manifest['status'] != 'COMPLETE' or manifest['split'] != 'DEV_FIT'
            or result['status'] != 'COMPLETE_IAD_RENDER'
            or manifest['checkpoint_sha256'] != training['checkpoint_sha256']
            or manifest['checkpoint_step'] != training['steps']
            or manifest['training_manifest_sha256'] != training['manifest_sha256']
            or manifest['dev_manifest_sha256'] != spec['dev']['result_sha256']
            or manifest['latent_source'] != training['latent_source']):
        raise ValueError('Render does not bind the declared complete checkpoint and DEV_FIT data')
    if (request['api'] != 'c3-v33-devfit-v1.1' or request['split'] != 'DEV_FIT'
            or request['gate_eligible'] is not False or request['profile'] != spec['profile']
            or request['candidate_arms'] != expected_arms
            or request['split_lock_sha256'] != spec['dev']['split_lock_sha256']
            or request['scorer_commit'] != manifest['scorer_commit']):
        raise ValueError('Scoring request differs from the exploratory C3 contract')
    items = request['items']
    if len(items) != spec['row_count'] or len({item['row_id'] for item in items}) != len(items):
        raise ValueError('Missing or duplicate DEV_FIT pairs')
    rows = manifest['rows']
    indexed = {(row['row_id'], row['arm']): row for row in rows}
    if len(indexed) != len(rows) or len(rows) != len(items)*len(expected_arms):
        raise ValueError('Incomplete or duplicate strength sweep')
    for item in items:
        identity = canonical[item['row_id']]
        if any(item.get(key) != value for key, value in identity.items()):
            raise ValueError('Scoring item differs from canonical DEV_FIT identity')
        if set(item['arms']) != {'C', 'X', *expected_arms}:
            raise ValueError('Candidate or reference arms are missing')
        for arm, strength in zip(expected_arms, spec['strengths']):
            row = indexed[(item['row_id'], arm)]
            expected_path = f"items/{item['row_id']}/{arm}.wav"
            pin = item['arms'][arm]
            if (row['path'] != expected_path or pin['path'] != 'iad-render/'+expected_path
                    or row['split'] != 'DEV_FIT' or str(row['source_id']) != str(item['source_id'])
                    or row['w'] != strength or row['checkpoint_sha256'] != training['checkpoint_sha256']
                    or row['sha256'] != pin['sha256']
                    or row['pcm_float32_sha256'] != pin['pcm_float32_sha256']):
                raise ValueError('Candidate waveform hash, identity or operating point changed')
            if (row['frames'] != 1323000 or row['score_support'] != [0, 1320960]
                    or row['sample_rate'] != 44100 or row['channels'] != 2 or row['export'] != 'FLOAT'
                    or row['starts'] != [0, 880640] or row['valid_samples'] != [1320960, 442360]
                    or row['fitted_gain'] is not False or row['fitted_lag'] is not False
                    or not math.isfinite(row['raw_chunk_peak'])
                    or not 0 <= row['raw_chunk_clipped_fraction'] <= 1):
                raise ValueError('Native support, export or raw-signal diagnostics changed')
    sources = len({str(item['source_id']) for item in items})
    if (manifest['n_sources'] != sources or result['n_sources'] != sources
            or result['n_rows'] != len(rows) or result['quality_metrics_computed'] != 0):
        raise ValueError('Render counts or metric scope disagree')
    return dict(n_sources=sources, n_pairs=len(items), n_waveforms=len(rows), arms=expected_arms)


def verify(folder):
    root = Path(__file__).resolve().parents[3]
    folder = (root/folder).resolve()
    assert folder.parent == root/'outputs/lanes/c2/jobs'
    job = json.loads((folder/'manifest.json').read_text())
    if job['purpose'] != 'iad-render' or job['status'] != 'COMPLETE' or not job['private_verified']:
        raise ValueError('Expected a terminal private C2 render')
    if sha(folder/'run.py') != job['script_sha256']:
        raise ValueError('Submitted renderer changed')
    for entry in job['outputs']:
        path = (root/entry['path']).resolve()
        if not path.is_relative_to(folder/'collected') or sha(path) != entry['sha256']:
            raise ValueError('Collected render artifact changed')
    _, spec = read_spec((folder/'run.py').read_text())
    output = folder/'collected'
    result_path = output/'iad-render-runtime/result.json'
    result = json.loads(result_path.read_text())
    manifest_path = output/'iad-render/manifest.json'
    request_path = output/'iad-render/scoring_request.json'
    if sha(manifest_path) != result['manifest_sha256'] or sha(request_path) != result['scoring_request_sha256']:
        raise ValueError('Worker and collected waveform manifests disagree')
    gpu = json.loads((output/'iad-train/gpu_preflight.json').read_text())
    if not gpu['pass'] or gpu['device_count'] != 2 or not all('T4' in name for name in gpu['devices']):
        raise ValueError('No proof of the actual renderer allocation')
    membership_path = root/'outputs/lanes/c2/DEV_FIT_rows_v33.jsonl'
    if sha(membership_path) != spec['membership_sha256']:
        raise ValueError('Canonical membership pin changed')
    canonical = {row['row_id']: row for row in map(json.loads, membership_path.read_text().splitlines())}
    manifest = json.loads(manifest_path.read_text())
    request = json.loads(request_path.read_text())
    checked = validate_records(spec, manifest, request, result, canonical)
    dev = json.loads((root/job['dev_result_path']).read_text())
    expected_ids = [row['row_id'] for row in dev['rows'][spec['row_start']:spec['row_start']+spec['row_count']]]
    if [row['row_id'] for row in request['items']] != expected_ids:
        raise ValueError('Rendered pairs differ from the prospectively selected shard')
    return dict(status='VERIFIED_IAD_RENDER_METADATA', utc=datetime.now(timezone.utc).isoformat(),
        kernel_ref=job['kernel_ref'], version=job['version'], result_sha256=sha(result_path),
        manifest_sha256=sha(manifest_path), scoring_request_sha256=sha(request_path),
        checkpoint_sha256=spec['training']['checkpoint_sha256'], checkpoint_step=spec['training']['steps'],
        **checked, quality_metrics_computed=0, waveform_bytes_remain_on_kaggle=True,
        scope='Render completion and transport metadata; C3 independently verifies waveform bytes and scores')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('folder'); parser.add_argument('--output')
    args = parser.parse_args(); proof = verify(args.folder)
    if args.output:
        path = Path(args.output).resolve()
        assert path.is_relative_to(Path(__file__).resolve().parents[3]/'outputs/lanes/c2')
        path.write_text(json.dumps(proof, indent=2)+'\n')
    print(json.dumps(proof, indent=2))
