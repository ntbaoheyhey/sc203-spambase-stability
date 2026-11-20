"""Verify C3's identity-only reference main/vocal join; never recompute scores."""
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import subprocess

from guards import ROOT, check_local
from account_pool_c4 import metadata
from kaggle_access import authenticate
from intake_v33_dft0_renderer import remote_small
from dispatch_io import read_status

PIN = '75b972039aef167e921b1d7bb7c67442c2789db8'
FOLDER = 'outputs/lanes/c3/joins/reference28_full_vocal_v33/'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, path):
    return subprocess.check_output(['git', 'show', pin + ':' + path])


def identity(row):
    return row['source_id'], row['row_id'], row['arm']


def main():
    check_local(ROOT)
    dest = Path('outputs/lanes/c4/scores/v33_reference_full_vocal_join')
    assert not dest.exists(), 'Preserve prior intake'
    join_raw = read(PIN, FOLDER + 'result.json')
    join = json.loads(join_raw)
    joined_raw = read(PIN, FOLDER + 'rows.jsonl')
    assert join['status'] == 'VERIFIED_METADATA_JOIN' and not join['numerical_recomputation']
    assert not join['local_audio_or_tensor_read'] and not join['gate_eligible']
    assert sha(joined_raw) == join['rows_sha256']
    joined = [json.loads(line) for line in joined_raw.splitlines()]
    assert len(joined) == join['n_rows'] == 84 and join['n_sources'] == 4
    components = {}
    observed_sources = {}
    for label in ['main', 'vocal']:
        source = join[label]
        folder = 'outputs/lanes/c3/jobs/' + source['job'] + '/'
        manifest = json.loads(read(PIN, folder + 'manifest.json'))
        assert manifest['status'] == 'COMPLETE' and manifest['version'] == source['version'] == 1
        raw = read(PIN, source['result_path'])
        assert sha(raw) == source['result_sha256']
        assert sha(read(PIN, source['proof_path'])) == source['proof_sha256']
        api = authenticate(manifest['account'])
        observed = metadata(api, 'kernel', source['kernel_ref'])
        assert observed['private'] and observed['version'] == 1
        assert observed['source_sha256'] == manifest['script_sha256']
        assert read_status(manifest['account'], source['kernel_ref']) == 'COMPLETE'
        assert sha(read(source['submission_commit'], folder + 'run.py')) == manifest['script_sha256']
        assert remote_small(api, source['kernel_ref'], manifest['result_path'], source['result_sha256']) == raw
        result = json.loads(raw)
        assert result['status'] == 'COMPLETE' and not result['failures'] and len(result['rows']) == 84
        serialized = ''.join(json.dumps(row, allow_nan=False) + '\n' for row in result['rows'])
        assert sha(serialized.encode()) == result['rows_sha256'] == source['rows_sha256']
        request_path = next(p['ref'] for p in manifest['inputs'] if p['sha256'] == source['request_sha256'])
        request_raw = read(source['submission_commit'], request_path)
        assert sha(request_raw) == source['request_sha256']
        request = json.loads(request_raw)
        request_items = {r['row_id']: r for r in request['items']}
        rows = {identity(r): r for r in result['rows']}
        assert len(rows) == 84
        for row in rows.values():
            item = request_items[row['row_id']]
            assert row['request_sha256'] == source['request_sha256']
            assert row['audio_pins'] == item['arms'] and row['reference_record'] == item['reference_record']
            for key in ['source_id', 'types', 'groups', 'vocal_label', 'split']:
                assert row[key] == item[key]
            for name, digest in row['source_hashes'].items():
                assert manifest['source_hashes'][name] == digest
                assert sha(read(source['submission_commit'], name)) == digest
        components[label] = rows
        observed_sources[label] = observed
    assert set(components['main']) == set(components['vocal']) == {identity(r) for r in joined}
    previous = json.loads(Path('outputs/lanes/c4/scores/v33_reference_full_p001/intake.json').read_text())
    assert previous['result_sha256'] == join['main']['result_sha256']
    bindings = []
    for row in joined:
        key = identity(row)
        main_row = components['main'][key]
        vocal_row = components['vocal'][key]
        for field, value in main_row.items():
            if field not in {'vocal', 'coverage_status'}:
                assert row[field] == value
        for field in ['source_id', 'row_id', 'arm', 'split', 'types', 'groups', 'vocal_label',
                      'audio_pins', 'reference_record', 'score_support', 'split_lock_sha256']:
            assert main_row[field] == vocal_row[field]
        assert row['vocal'] == vocal_row['vocal'] and row['original_main_vocal'] == main_row['vocal']
        assert row['coverage_status'] == 'MAIN_AND_VOCAL_JOINED_DISTRIBUTION_FAD_PENDING'
        assert row['alignment'] == 'raw' and row['gain_fit'] is False and row['gate_eligible'] is False
        for label, source_row in [('main', main_row), ('vocal', vocal_row)]:
            component = row['component_provenance'][label]
            assert all(component[k] == v for k, v in join[label].items())
            assert component['source_hashes'] == source_row['source_hashes']
        pin = row['vocal']['pin']
        assert pin['shifts'] == 0 and pin['seed'] == 20261118 and pin['segment_seconds'] == 7.8
        assert pin['tf32_matmul'] is False and pin['tf32_cudnn'] is False
        assert pin['reference_kind'] == 'separator_pseudo_reference'
        bindings.append(dict(source_id=key[0], row_id=key[1], arm=key[2],
            row_sha256=sha(json.dumps(row, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())))
    assert len({r['source_id'] for r in joined}) == 4 and len({r['row_id'] for r in joined}) == 28
    reduced = ''.join(json.dumps({k: v for k, v in r.items() if k != 'clap_embedding'},
                                allow_nan=False) + '\n' for r in joined)
    proof = dict(utc=datetime.now(timezone.utc).isoformat(), c3_commit=PIN,
        join_result_sha256=sha(join_raw), original_joined_rows_sha256=sha(joined_raw),
        portable_rows_sha256=sha(reduced.encode()), components={k: join[k] for k in ['main', 'vocal']},
        private_sources=observed_sources, row_bindings=bindings, n_sources=4, n_pairs=28, n_rows=84,
        all_original_main_values_unchanged=True, all_original_vocal_values_unchanged=True,
        distribution_fad_status=join['distribution_fad_status'], embedding_values_retained_locally=False,
        numerical_recomputation=False, local_audio_reads=0, local_tensor_reads=0, gate_eligible=False,
        scope='Reference X/S/Cv main and pseudo-reference vocal coverage only; no IAD full result or FAD')
    dest.mkdir(parents=True)
    (dest/'join_result.json').write_bytes(join_raw)
    (dest/'rows.jsonl').write_text(reduced)
    (dest/'intake.json').write_text(json.dumps(proof, indent=2) + '\n')
    print(json.dumps({k: proof[k] for k in ['c3_commit', 'n_sources', 'n_pairs', 'n_rows', 'original_joined_rows_sha256']}))


if __name__ == '__main__':
    main()
