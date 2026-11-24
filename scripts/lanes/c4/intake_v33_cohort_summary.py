"""Intake C3's partitioned 28-source summary without numerical recomputation."""
import argparse
import ast
import base64
from collections import defaultdict
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import zlib

from guards import ROOT, check_local
from account_pool_c4 import metadata
from kaggle_access import authenticate
from dispatch_io import read_status
from intake_v33_dft0_renderer import remote_small

JOB = 'c3-v33-blend-m1-cohort28-summary-r1'
SCORER = 'aa1b21ce3106d75e6d771af9cf671dc9d2008ecc'
METADATA_PIN = '1658554614e6c5772414a6d2c7de6985c0feffe8'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, name):
    return subprocess.check_output(['git', 'show', pin + ':' + name], cwd=ROOT)


def metadata_functions(pin):
    """Load only the inspected identity/missingness validators, never aggregation."""
    namespace = dict(hashlib=hashlib, json=json, math=math, defaultdict=defaultdict)
    sources = {
        'src/lanes/c3/score_cohort_v33.py': {'digest', 'bind_cohort'},
        'scripts/lanes/c3/verify_cohort_summary_v33.py': {'finite', 'defined', 'validate_tables'},
    }
    hashes = {}
    for name, wanted in sources.items():
        raw = read(METADATA_PIN, name)
        assert raw == read(pin, name), 'C3 metadata validator changed; review before execution'
        hashes[name] = sha(raw)
        tree = ast.parse(raw, filename=name)
        nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in wanted]
        assert {n.name for n in nodes} == wanted
        exec(compile(ast.Module(body=nodes, type_ignores=[]), name, 'exec'), namespace)
    return namespace, hashes


def main(args):
    check_local(ROOT)
    assert re.fullmatch('[0-9a-f]{40}', args.pin) and re.fullmatch('[0-9a-f]{64}', args.result_sha256)
    dest = Path('outputs/lanes/c4/scores/v33_blend_m1_cohort28_summary')
    assert not dest.exists(), 'Preserve existing intake'
    remote = subprocess.check_output(['git', 'ls-remote', 'origin', 'refs/heads/lane/c3-verify'], text=True).split()[0]
    subprocess.run(['git', 'merge-base', '--is-ancestor', args.pin, remote], check=True)
    folder = 'outputs/lanes/c3/jobs/' + JOB + '/'
    manifest = json.loads(read(args.pin, folder + 'manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['private_verified'] and manifest['version'] == 1
    script = read(manifest['submission_commit'], folder + 'run.py')
    assert sha(script) == manifest['script_sha256']
    assignments = [n for n in ast.parse(script).body if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in n.targets)]
    assert len(assignments) == 1
    payload = json.loads(zlib.decompress(base64.b64decode(ast.literal_eval(assignments[0].value))))
    spec = payload['spec']
    for name, body in payload['files'].items():
        assert sha(body.encode()) == spec['source_hashes'][name] == manifest['source_hashes'][name]
        assert body.encode() == read(spec['code_commit'], name)
    outputs = {p['path']: p for p in manifest['outputs']}
    collected = folder + 'collected/'
    result_path = collected + manifest['result_path']
    raw = read(args.pin, result_path)
    assert sha(raw) == args.result_sha256 == outputs[result_path]['sha256']
    assert len(raw) == outputs[result_path]['bytes'] < 5_000_000
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE' and result['profile'] == 'fast'
    assert result['cohort'] == 'DEV_FIT196_offset28'
    assert (result['n_sources'], result['n_pairs'], result['bound_score_rows']) == (28, 196, 2352)
    for key in ['score_results', 'split_lock_sha256', 'source_hashes', 'arms', 'seed', 'bootstrap_draws',
                'requested_harness_commit', 'numerical_source_hashes']:
        assert result[key] == spec[key]
    assert spec['requested_harness_commit'] == SCORER and spec['seed'] == 20261120 and spec['bootstrap_draws'] == 10000
    assert spec['arms'] == {'S': 0.0, **{f'BLEND_{i:02d}': i / 10 for i in range(1, 10)}, 'X': 1.0, 'M1': None}
    assert not any(result[k] for k in ['selection_performed', 'pareto_claim', 'gate_eligible', 'protected_data_used'])
    assert result['controls'] and all(result['controls'].values())
    for name, digest in spec['numerical_source_hashes'].items():
        assert sha(read(SCORER, name)) == digest
    originals, membership = [], []
    assert len(spec['score_results']) == 7
    for shard, pin in zip(range(2, 9), spec['score_results']):
        prior_folder = Path(f'outputs/lanes/c4/scores/v33_blend_m1_fast_p{shard:03d}')
        prior = json.loads((prior_folder / 'intake.json').read_text())
        assert sha((prior_folder / 'rows.jsonl').read_bytes()) == prior['portable_rows_sha256']
        assert pin['job'] == f'c3-v33-blend-m1-p{shard:03d}-fast-r1'
        assert pin['sha256'] == prior['result_sha256'] and pin['rows_sha256'] == prior['rows_sha256']
        assert pin['request_sha256'] == prior['request_sha256']
        assert pin['kernel_ref'] == prior['private_source']['ref'] and pin['version'] == 1
        assert pin['submission_commit'] == prior['submission_commit']
        original_raw = read(prior['c3_commit'], prior['result_path'])
        assert sha(original_raw) == pin['sha256']
        originals.append(json.loads(original_raw))
        request_raw = Path(prior['c4_request_path']).read_bytes()
        assert sha(request_raw) == prior['c4_request_sha256']
        membership.extend({k: item[k] for k in ['row_id', 'source_id', 'types', 'groups', 'vocal_label']}
                          for item in json.loads(request_raw)['items'])
    assert {r['row_id']: r for r in spec['membership']} == {r['row_id']: r for r in membership}
    old_sources = set(json.loads(Path('outputs/lanes/c4/scores/v33_blend_m1_fast_p001/intake.json').read_text())['source_ids'])
    assert old_sources.isdisjoint(r['source_id'] for r in membership)
    validators, validator_hashes = metadata_functions(args.pin)
    # The cohort binder must be the exact adapter in the submitted package.
    assert validator_hashes['src/lanes/c3/score_cohort_v33.py'] == spec['source_hashes']['src/lanes/c3/score_cohort_v33.py']
    scored, expected_origins = validators['bind_cohort'](spec, originals)
    assert result['input_rows_sha256'] == scored['rows_sha256']
    root = Path(manifest['result_path']).parent
    blobs, tables, source_rows, origins = {}, [], [], []
    for kind in ['partitioned_tables', 'original_provenance']:
        for pin in result[kind]:
            relative = Path(pin['path'])
            assert not relative.is_absolute() and '..' not in relative.parts and relative.suffix == '.json'
            pattern = r'tables/stratum_[0-9]{3}\.json' if kind == 'partitioned_tables' else r'provenance/shard_[0-9]{3}\.json'
            assert re.fullmatch(pattern, relative.as_posix())
            assert relative.as_posix() not in blobs
            path = collected + (root / relative).as_posix()
            part_raw = read(args.pin, path)
            assert sha(part_raw) == pin['sha256'] == outputs[path]['sha256']
            assert len(part_raw) == pin['bytes'] == outputs[path]['bytes'] < 4_800_000
            blobs[relative.as_posix()] = part_raw
            part = json.loads(part_raw)
            if kind == 'partitioned_tables':
                assert (part['stratum_kind'], part['stratum']) == (pin['stratum_kind'], pin['stratum'])
                assert len(part['tables']) == pin['n_tables'] and len(part['source_rows']) == pin['n_source_rows']
                assert all((r['stratum_kind'], r['stratum']) == (pin['stratum_kind'], pin['stratum'])
                           for r in part['tables'] + part['source_rows'])
                tables.extend(part['tables']); source_rows.extend(part['source_rows'])
            else:
                assert part['input'] == pin['input'] and len(part['original_rows']) == pin['n_rows']
                origins.append(part)
    assert len(tables) == result['n_tables'] and len(source_rows) == result['n_source_rows']
    assert all(row['alpha'] == spec['arms'][row['arm']] for row in tables)
    assert origins == expected_origins
    validators['validate_tables'](spec, result, scored, tables, source_rows)
    proof_path = 'outputs/lanes/c3/provenance/' + JOB + '_verified.json'
    proof_raw = read(args.pin, proof_path); proof = json.loads(proof_raw)
    assert proof['status'] == 'VERIFIED_BOUND_COHORT_SUMMARY' and proof['result_sha256'] == args.result_sha256
    assert (proof['n_sources'], proof['n_pairs'], proof['bound_score_rows']) == (28, 196, 2352)
    assert proof['tables'] == len(tables) and proof['source_rows'] == len(source_rows)
    assert proof['submission_commit'] == manifest['submission_commit'] and proof['score_results'] == spec['score_results']
    assert proof['kernel_ref'] == manifest['kernel_ref'] and proof['version'] == 1
    api = authenticate(manifest['account'])
    source = metadata(api, 'kernel', manifest['kernel_ref'])
    assert source['private'] and source['version'] == 1 and source['source_sha256'] == manifest['script_sha256']
    assert read_status(manifest['account'], manifest['kernel_ref']) == 'COMPLETE'
    assert remote_small(api, manifest['kernel_ref'], manifest['result_path'], args.result_sha256) == raw
    for relative, part_raw in blobs.items():
        assert remote_small(api, manifest['kernel_ref'], (root / relative).as_posix(), sha(part_raw)) == part_raw
    dest.mkdir(parents=True)
    for relative, part_raw in blobs.items():
        path = dest / relative; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(part_raw)
    (dest / 'summary.json').write_bytes(raw)
    (dest / 'overall.json').write_text(json.dumps([r for r in tables if r['stratum_kind'] == 'all'],
        ensure_ascii=False, indent=2, allow_nan=False) + '\n')
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), c3_commit=args.pin, result_path=result_path,
        result_sha256=args.result_sha256, private_source=source, submission_commit=manifest['submission_commit'],
        c3_proof_path=proof_path, c3_proof_sha256=sha(proof_raw), validator_hashes=validator_hashes,
        metadata_validator_pin=METADATA_PIN,
        n_sources=28, n_pairs=196, bound_score_rows=2352, tables=len(tables), source_rows=len(source_rows),
        score_results=spec['score_results'], source_hashes=spec['source_hashes'], seed=20261120, bootstrap_draws=10000,
        missing_full_endpoints=result['missing_full_endpoints'],
        files={p.relative_to(dest).as_posix(): sha(p.read_bytes()) for p in dest.rglob('*') if p.is_file()},
        local_statistical_execution=False, local_audio_reads=0, local_model_calls=0,
        gate_eligible=False, pareto_claim=False, scope='C3 pointwise exploratory source bootstrap; expanded cohort separate from E2 n4')
    (dest / 'intake.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: receipt[k] for k in ['c3_commit', 'result_sha256', 'n_sources', 'n_pairs', 'tables']}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--pin', required=True)
    parser.add_argument('--result-sha256', required=True)
    main(parser.parse_args())
