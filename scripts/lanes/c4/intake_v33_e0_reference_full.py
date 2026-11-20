"""Verify and copy C3's E0 PQ supplement without local statistical execution."""
import csv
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

PIN = '2660ea5c0103021e97723e6d0155a6d072f7b6c3'
FOLDER = 'outputs/lanes/c3/jobs/c3-v33-e0-reference-full-r1/'
RESULT_SHA = '31dfe57800ecc848472a4261efda0d692162e73e99cff534f94caf657ffda4d6'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=None)
def read(pin, name):
    return subprocess.check_output(['git', 'show', pin+':'+name], cwd=ROOT)


def main():
    check_local(ROOT)
    dest = Path('outputs/lanes/c4/scores/v33_e0_reference_full')
    assert not dest.exists(), 'Preserve the prior intake'
    manifest = json.loads(read(PIN, FOLDER+'manifest.json'))
    raw = read(PIN, FOLDER+'collected/'+manifest['result_path'])
    assert sha(raw) == RESULT_SHA and len(raw) < 5_000_000
    assert manifest['status'] == 'COMPLETE' and manifest['version'] == 1
    assert manifest['private_verified']
    assert sha(read(manifest['submission_commit'], FOLDER+'run.py')) == manifest['script_sha256']
    for item in manifest['inputs']:
        assert sha(read(manifest['submission_commit'], item['ref'])) == item['sha256']
    api = authenticate('vanthinhh')
    source = metadata(api, 'kernel', manifest['kernel_ref'])
    assert source['private'] and source['version'] == 1
    assert source['source_sha256'] == manifest['script_sha256']
    assert remote_small(api, source['ref'], manifest['result_path'], RESULT_SHA) == raw
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE' and result['campaign'] == 'v33' and result['task'] == 'D.4'
    assert result['gate_eligible'] is False and result['reserve_or_gate_used'] is False
    assert result['seed'] == 20261120 and result['bootstrap_draws'] == 10000
    assert len(result['tables']) == len(result['coverage']) == 81
    assert len(result['covariance']) == 27 and len(result['source_deltas']) == 159
    prior = json.loads(Path('outputs/lanes/c4/scores/v33_reference_full_p001/intake.json').read_text())
    assert len(result['score_results']) == 1
    assert result['score_results'][0]['sha256'] == prior['result_sha256']
    for name, digest in result['source_hashes'].items():
        assert sha(read(manifest['submission_commit'], name)) == digest
    lock_raw = read(PIN, 'outputs/lanes/c3/splits_v33/lock.json')
    assert sha(lock_raw) == result['split_lock_sha256']
    members = {r['row_id']: r for r in map(json.loads,
        read(PIN, 'outputs/lanes/c3/splits_v33/DEV_FIT_rows.jsonl').splitlines())}
    sources = {'1184762', '1290444', '1492585', '1683638'}
    metrics = {'mel_ssim', 'mmsnr', 'pq'}
    keys = set()
    for table, coverage in zip(result['tables'], result['coverage']):
        assert all(table[k] == v for k, v in coverage.items())
        assert table['profile'] == 'full' and table['contrast'] == 'Cv_FLOAT-S'
        assert table['input_result_sha256'] == prior['result_sha256']
        assert table['metric'] in metrics and set(table['source_ids']) <= sources
        assert table['n_sources'] == len(table['source_ids'])
        key = tuple(table[k] for k in ['contrast', 'metric', 'stratum_kind', 'stratum'])
        assert key not in keys
        keys.add(key)
        if table['n_sources'] < 2:
            assert table['status'] == 'INSUFFICIENT_SOURCE_PAIRS'
            assert table.get('mean_ci95') is None and table.get('paired_sd_ci95') is None
            assert table['paired_sd'] is None and table['power'] == []
    delta_keys = set()
    for row in result['source_deltas']:
        assert row['profile'] == 'full' and row['contrast'] == 'Cv_FLOAT-S'
        assert row['metric'] in metrics and row['source_id'] in sources
        assert row['n_variants'] == len(row['variant_ids'])
        assert all(members[p]['source_id'] == row['source_id'] and
                   members[p]['split'] == 'DEV_FIT' for p in row['variant_ids'])
        key = tuple(row[k] for k in ['contrast', 'metric', 'stratum_kind', 'stratum', 'source_id'])
        assert key not in delta_keys
        delta_keys.add(key)
    overall = [r for r in result['tables'] if r['stratum_kind'] == r['stratum'] == 'all']
    assert len(overall) == 3 and {r['metric'] for r in overall} == metrics
    assert all(r['n_sources'] == 4 and r['paired_variants'] == 28 and
               not r['missing_variants'] for r in overall)
    dest.mkdir(parents=True)
    (dest/'result.json').write_bytes(raw)
    (dest/'overall.json').write_text(json.dumps(overall, ensure_ascii=False, indent=2)+'\n')
    for name, rows in [('tables.csv', result['tables']), ('source_deltas.csv', result['source_deltas'])]:
        fields = list(dict.fromkeys(k for row in rows for k in row))
        with (dest/name).open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
    proof = dict(utc=datetime.now(timezone.utc).isoformat(), c3_commit=PIN,
        private_source=source, result_sha256=RESULT_SHA, result_bytes=len(raw),
        score_results=result['score_results'], source_hashes=result['source_hashes'],
        split_lock_sha256=result['split_lock_sha256'],
        n_sources=4, n_pairs=28, tables=81, covariance_tables=27, source_deltas=159,
        bootstrap_draws=result['bootstrap_draws'], seed=result['seed'],
        unit=result['unit'], variance_scope=result['variance_scope'],
        alpha_scope=result['alpha_scope'], joint_go_power=result['joint_go_power'],
        unestimated=result['unestimated'], controls=result['controls'],
        files={p.name: sha(p.read_bytes()) for p in dest.iterdir()},
        numerical_aggregation_performed=False, local_audio_reads=0,
        gate_eligible=False, panel_selected=False,
        prior_e0_324_tables_preserved_separately=True,
        scope='E0 supplement copied from C3; same reference cohort, not independent evidence')
    (dest/'intake.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({k: proof[k] for k in ['c3_commit', 'result_sha256', 'n_sources',
        'n_pairs', 'tables', 'covariance_tables', 'source_deltas']}))


if __name__ == '__main__':
    main()
