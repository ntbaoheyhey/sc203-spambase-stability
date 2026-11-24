"""Verify C3 clean-reference bindings; retain no embedding values or statistics."""
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess

from guards import ROOT, check_local
from account_pool_c4 import metadata
from kaggle_access import authenticate
from dispatch_io import read_status
from intake_v33_dft0_renderer import remote_small

PIN = '02b035a9cdb0ab8efd591b2548b571426b2616d2'
SCORER = 'aa1b21ce3106d75e6d771af9cf671dc9d2008ecc'
JOB = 'c3-v33-clean-clap-r1'
RESULT = '9c3e024fccb3f44c5c8195c7b343de4e768a8ad5c05700518c84e48e2f1a2712'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, path):
    return subprocess.check_output(['git', 'show', pin + ':' + path], cwd=ROOT)


def main():
    check_local(ROOT)
    dest = Path('outputs/lanes/c4/provenance/clean_clap_intake_v33.json')
    assert not dest.exists(), 'Preserve the prior intake'
    remote = subprocess.check_output(['git', 'ls-remote', 'origin',
                                     'refs/heads/lane/c3-verify'], text=True).split()[0]
    subprocess.run(['git', 'merge-base', '--is-ancestor', PIN, remote], check=True)
    folder = 'outputs/lanes/c3/jobs/' + JOB + '/'
    manifest = json.loads(read(PIN, folder + 'manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['private_verified'] and manifest['version'] == 1
    assert sha(read(manifest['submission_commit'], folder + 'run.py')) == manifest['script_sha256']
    path = folder + 'collected/' + manifest['result_path']
    raw = read(PIN, path)
    bound = next(p for p in manifest['outputs'] if p['path'] == path)
    assert len(raw) == bound['bytes'] < 5_000_000 and sha(raw) == bound['sha256'] == RESULT
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE' and not result['failures']
    assert result['n_sources'] == result['n_sources_requested'] == len(result['rows']) == 4
    assert result['model_calls'] == 8 and result['gpu_calls'] == result['pq_calls'] == 0
    assert result['runtime']['device'] == 'cpu' and result['gate_eligible'] is False
    assert result['anchor_all_exact'] is False
    serialized = ''.join(json.dumps(r, allow_nan=False) + '\n' for r in result['rows'])
    assert sha(serialized.encode()) == result['rows_sha256']
    for name, digest in result['source_hashes'].items():
        assert manifest['source_hashes'][name] == digest == sha(read(manifest['submission_commit'], name))
    for name, digest in result['numerical_source_hashes'].items():
        assert digest == sha(read(SCORER, name))
    proof_path = 'outputs/lanes/c3/provenance/' + JOB + '_verified.json'
    proof_raw = read(PIN, proof_path)
    proof = json.loads(proof_raw)
    assert proof['status'] == 'VERIFIED_BOUND_CLEAN_CLAP' and proof['result_sha256'] == RESULT
    assert proof['embedding_dimension'] == 512 and proof['fad_computed'] is False
    assert proof['reference_result'] == result['reference_result']
    prior = json.loads(Path('outputs/lanes/c4/scores/v33_reference_full_p001/intake.json').read_text())
    assert result['reference_result']['sha256'] == prior['result_sha256']
    reference_raw = read(prior['c3_commit'], prior['result_path'])
    assert sha(reference_raw) == prior['result_sha256']
    reference = json.loads(reference_raw)
    assert reference['split_lock_sha256'] == result['split_lock_sha256']
    references = {(r['source_id'], r['row_id'], r['arm']): r for r in reference['rows']}
    assert len(references) == 84
    metadata_rows = []
    seen = set()
    for row, repeat in zip(result['rows'], proof['anchor_repeats']):
        source, row_id = row['source_id'], row['row_id']
        assert source not in seen
        seen.add(source)
        original = references[(source, row_id, 'S')]
        assert row['clean_pin'] == original['audio_pins']['C']
        assert row['clean_pcm_sha256'] == row['clean_pin']['pcm_float32_sha256']
        anchor = row['anchor']
        assert anchor['arm'] == 'S' and anchor['audio_pin'] == original['audio_pins']['S']
        assert anchor['pcm_sha256'] == anchor['audio_pin']['pcm_float32_sha256']
        assert anchor['result_sha256'] == prior['result_sha256']
        assert row['score_support'] == original['score_support'] == [0, 1320960]
        assert row['sample_rate'] == 44100 and row['gate_eligible'] is False
        assert row['scorer_binding'] == original['scorer_binding'] == result['scorer_binding']
        assert row['clap_recipe'] == original['clap_recipe']
        assert len(row['embedding']) == len(anchor['observed_embedding']) == 512
        assert repeat['source_id'] == source and repeat['row_id'] == row_id
        assert repeat['exact_embedding'] == anchor['exact_embedding'] is False
        assert repeat['maximum_absolute_delta_reported_by_kaggle'] == anchor['maximum_absolute_delta']
        reduced = {k: v for k, v in row.items() if k not in {'embedding', 'anchor'}}
        reduced['anchor'] = {k: v for k, v in anchor.items() if k != 'observed_embedding'}
        reduced['original_row_sha256'] = sha(json.dumps(row, sort_keys=True, allow_nan=False).encode())
        metadata_rows.append(reduced)
    assert seen == {r['source_id'] for r in reference['rows']}
    api = authenticate(manifest['account'])
    source = metadata(api, 'kernel', manifest['kernel_ref'])
    assert source['private'] and source['version'] == 1 and source['source_sha256'] == manifest['script_sha256']
    assert read_status(manifest['account'], manifest['kernel_ref']) == 'COMPLETE'
    assert remote_small(api, manifest['kernel_ref'], manifest['result_path'], RESULT) == raw
    intake = dict(utc=datetime.now(timezone.utc).isoformat(), c3_commit=PIN,
        private_source=source, result_path=path, result_sha256=RESULT, result_bytes=len(raw),
        rows_sha256=result['rows_sha256'], proof_path=proof_path, proof_sha256=sha(proof_raw),
        numerical_scorer_commit=SCORER, numerical_source_hashes=result['numerical_source_hashes'],
        source_hashes=result['source_hashes'], reference_result=result['reference_result'],
        metadata_rows=metadata_rows, n_sources=4, embedding_dimension=512,
        model_calls_on_kaggle=8, gpu_calls=0, pq_calls=0, anchor_all_exact=False,
        fad_computed=False, embedding_values_retained_locally=False,
        numerical_recomputation=False, local_audio_reads=0, local_model_calls=0,
        gate_eligible=False, scope='C1 CLAP reference coverage for the original E2 four-source cohort; not MSR FAD-CLAP or a FAD estimate')
    dest.write_text(json.dumps(intake, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: intake[k] for k in ['c3_commit', 'result_sha256', 'n_sources', 'anchor_all_exact', 'fad_computed']}))


if __name__ == '__main__':
    main()
