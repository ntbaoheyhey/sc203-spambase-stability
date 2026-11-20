"""Verify C3's source-level lag/gain summary without local signal analysis."""
from datetime import datetime, timezone
import json
from pathlib import Path

from account_pool_c2 import c2_guard, metadata
from intake_c3_fast import read, remote_result, sha
from kaggle_access import authenticate
from verify_full_runtime_audit_v33 import bundle

ROOT = Path(__file__).resolve().parents[3]
PIN = 'ec4c2a5dc55a25dfaedc06c481dc8ef037492f10'
JOB = 'c3-v33-iad-e2-diag-summary-r1'


def main():
    leases = c2_guard()
    folder = 'outputs/lanes/c3/jobs/' + JOB
    manifest = json.loads(read(PIN, folder + '/manifest.json'))
    assert manifest['status'] == 'COMPLETE' and manifest['private_verified'] and manifest['version'] == 1
    assert manifest['account'] in leases['leases']['C3']
    script = read(PIN, folder + '/run.py')
    assert sha(script) == manifest['script_sha256']
    assert script == read(manifest['submission_commit'], folder + '/run.py')
    package = bundle(script)
    spec = package['spec']
    for item in manifest['inputs']:
        assert sha(read(manifest['submission_commit'], item['ref'])) == item['sha256']
    for path, text in package['files'].items():
        assert text.encode() == read(spec['code_commit'], path)
        assert sha(text.encode()) == spec['source_hashes'][path]
    raw = read(PIN, folder + '/collected/' + manifest['result_path'])
    assert sha(raw) == '3bcc7bad1a599e42d28cfb403240d34e51149f3fecf2cfbf04458499f48dca97'
    outputs = {entry['path']: entry['sha256'] for entry in manifest['outputs']}
    assert outputs[folder + '/collected/' + manifest['result_path']] == sha(raw)
    result = json.loads(raw)
    assert result['status'] == 'COMPLETE'
    for key in ['diagnostic_result', 'request_sha256', 'split_lock_sha256', 'source_hashes', 'arms', 'seed', 'bootstrap_draws']:
        assert result[key] == spec[key]
    assert result['seed'] == 20261120 and result['bootstrap_draws'] == 10000
    assert not any(result[key] for key in ['gain_fit', 'alignment_applied', 'gate_eligible', 'selection_performed'])
    assert all(result[key] == 0 for key in ['audio_reads', 'model_calls', 'scorer_calls'])
    original_raw = (ROOT / 'outputs/lanes/c2/scores/iad_e2_wave_diagnostics_v33/result.json').read_bytes()
    original = json.loads(original_raw)
    assert sha(original_raw) == spec['diagnostic_result']['sha256']
    assert result['original_rows'] == original['rows'] and result['request_sha256'] == original['request_sha256']
    assert result['n_rows'] == len(result['original_rows']) == 140 and result['n_sources'] == 4
    items = {item['row_id']: item for item in spec['items']}
    assert len(items) == 28 and len({item['source_id'] for item in items.values()}) == 4
    source_for = {row['row_id']: row['source_id'] for row in original['rows']}
    assert source_for == {key: item['source_id'] for key, item in items.items()}
    identities = {(row['row_id'], row['arm']) for row in original['rows']}
    assert len(identities) == 140
    assert len(result['tables']) == 350 and len(result['source_rows']) == 840
    key = lambda row: (row['arm'], row['metric'], row['stratum_kind'], row['stratum'])
    tables = {key(row): row for row in result['tables']}
    assert len(tables) == 350
    grouped = {identity: [] for identity in tables}
    for row in result['source_rows']:
        table = tables[key(row)]
        assert row['source_id'] in table['source_ids']
        assert len(row['variant_ids']) == len(set(row['variant_ids']))
        for variant in row['variant_ids']:
            assert (variant, row['arm']) in identities and source_for[variant] == row['source_id']
            if row['stratum_kind'] == 'group':
                assert row['stratum'] in items[variant]['groups']
        grouped[key(row)].append(row)
    for identity, table in tables.items():
        assert table['n_sources'] == len(table['source_ids']) == len(set(table['source_ids'])) == len(grouped[identity])
        assert table['n_pairs'] == sum(len(row['variant_ids']) for row in grouped[identity])
        assert table['n_pairs'] + len(table['missing']) == table['eligible_pairs']
        assert table['metric'] in result['metric_definitions']
        if table['n_sources'] >= 2:
            assert table['status'] == 'EXPLORATORY_SOURCE_BOOTSTRAP' and table['undefined_bootstrap_draws'] == 0
        else:
            assert table['ci95'] is None
    api = authenticate(manifest['account'])
    live = metadata(api, 'kernel', manifest['kernel_ref'])
    assert live['private'] and live['version'] == 1 and live['source_sha256'] == sha(script)
    assert remote_result(api, manifest['kernel_ref'], manifest['result_path'], sha(raw)) == raw
    proof = dict(status='VERIFIED_E2_DIAGNOSTIC_SOURCE_SUMMARY', utc=datetime.now(timezone.utc).isoformat(),
        c3_pin=PIN, result_sha256=sha(raw), private_source=live, original_result_sha256=sha(original_raw),
        original_rows_preserved=True, n_sources=4, n_pairs=28, original_rows=140, tables=350, source_rows=840,
        bootstrap_draws=10000, seed=20261120, local_signal_analysis=False, local_statistical_computation=False,
        alignment_applied=False, gain_fit=False, selection_performed=False, gate_eligible=False,
        warning=result['warning'], scope='Exploratory raw waveform diagnostics; not listening labels or proof of no audible artifact')
    out = ROOT / 'outputs/lanes/c2/scores/iad_e2_diagnostic_summary_v33'
    assert not out.exists()
    out.mkdir()
    (out / 'result.json').write_bytes(raw)
    (out / 'intake.json').write_text(json.dumps(proof, indent=2) + '\n')
    (out / 'tables.csv').write_bytes(read(PIN, 'outputs/lanes/c3/summaries/' + JOB + '.csv'))
    print(json.dumps(proof), flush=True)


if __name__ == '__main__':
    main()
