"""Bind CPU supplements to submitted sources; no local model or statistics."""
import argparse
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import subprocess
import zlib


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(job):
    assert job.startswith('c3-v33-') and '/' not in job
    folder = Path('outputs/lanes/c3/jobs') / job
    manifest = json.loads((folder / 'manifest.json').read_text())
    assert manifest['status'] == 'COMPLETE' and manifest['private_verified']
    metadata = json.loads((folder / 'kernel-metadata.json').read_text())
    assert metadata['is_private'] and not metadata['enable_gpu']
    raw = (folder / 'run.py').read_bytes()
    assert sha(raw) == manifest['script_sha256']
    assert raw == subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(folder / 'run.py')])
    tree = ast.parse(raw)
    blob = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'BLOB' for t in n.targets))
    payload = json.loads(zlib.decompress(base64.b64decode(blob)))
    spec = payload['spec']
    for name, source in payload['files'].items():
        assert sha(source.encode()) == spec['source_hashes'][name]
        assert source.encode() == subprocess.check_output(['git', 'show', spec['code_commit'] + ':' + name])
    for output in manifest['outputs']:
        data = Path(output['path']).read_bytes()
        assert len(data) == output['bytes'] and sha(data) == output['sha256']
    path = folder / 'collected' / manifest['result_path']
    result = json.loads(path.read_text())
    assert result['status'] == 'COMPLETE' and result['gate_eligible'] is False
    assert result['source_hashes'] == spec['source_hashes']
    assert result['split_lock_sha256'] == spec['split_lock_sha256']
    return folder, manifest, spec, path, result


def local_original(pin):
    job = pin['kernel_ref'].split('/')[1].removeprefix('sc203-')
    path = Path('outputs/lanes/c3/jobs') / job / 'collected' / pin['path']
    assert sha(path.read_bytes()) == pin['sha256']
    return json.loads(path.read_text())


def finite_vector(values):
    assert len(values) == 512
    assert all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in values)


def clean_clap(folder, spec, result):
    assert not result['failures']
    assert result['reference_result'] == spec['reference_result']
    assert result['numerical_source_hashes'] == spec['numerical_source_hashes']
    assert result['runtime']['device'] == 'cpu'
    assert result['pq_calls'] == result['gpu_calls'] == 0
    original_path = Path('outputs/lanes/c3/jobs/c3-v33-reference28-full-r3/collected') / spec['reference_result']['path']
    assert sha(original_path.read_bytes()) == spec['reference_result']['sha256']
    original = json.loads(original_path.read_text())
    assert original['request_sha256'] == spec['reference_request_sha256']
    assert original['split_lock_sha256'] == spec['split_lock_sha256']
    anchors = {(r['row_id'], r['arm']): r for r in original['rows']}
    items = {item['source_id']: item for item in spec['items']}
    assert len(items) == len(spec['items']) == result['n_sources_requested'] == 4
    rows = {row['source_id']: row for row in result['rows']}
    assert len(rows) == len(result['rows']) == result['n_sources'] == len(items)
    assert rows.keys() == items.keys() and result['model_calls'] == 2 * len(items)
    rows_path = folder / 'collected/c3-v33-clean-clap/rows.jsonl'
    # The initial collection allowlist omitted this redundant sidecar. Validate
    # the producer's exact serialization from the fully bound result if absent;
    # do not invent a downloaded file or recompute embeddings.
    raw_rows = (rows_path.read_bytes() if rows_path.exists() else
                ''.join(json.dumps(row, allow_nan=False) + '\n' for row in result['rows']).encode())
    assert sha(raw_rows) == result['rows_sha256']
    assert [json.loads(line) for line in raw_rows.splitlines()] == result['rows']
    repeats = []
    for source, row in rows.items():
        item = items[source]
        assert row['row_id'] == item['row_id'] and row['clean_pin'] == item['arms']['C']
        assert row['clean_pcm_sha256'] == item['arms']['C']['pcm_float32_sha256']
        assert row['score_support'] == [0, 1320960] and row['sample_rate'] == 44100
        assert row['gate_eligible'] is False
        original_anchor = anchors[(item['row_id'], 'S')]
        assert original_anchor['audio_pins']['C'] == item['arms']['C']
        assert row['scorer_binding'] == result['scorer_binding'] == original_anchor['scorer_binding']
        assert row['clap_recipe'] == original_anchor['clap_recipe']
        finite_vector(row['embedding'])
        anchor = row['anchor']
        finite_vector(anchor['observed_embedding'])
        finite_vector(original_anchor['clap_embedding'])
        assert anchor['arm'] == 'S'
        assert anchor['audio_pin'] == original_anchor['audio_pins']['S'] == item['arms']['S']
        assert anchor['pcm_sha256'] == item['arms']['S']['pcm_float32_sha256']
        assert anchor['result_sha256'] == spec['reference_result']['sha256']
        identical = anchor['observed_embedding'] == original_anchor['clap_embedding']
        assert anchor['exact_embedding'] is identical
        delta = anchor['maximum_absolute_delta']
        assert math.isfinite(delta) and delta >= 0 and (delta == 0) is identical
        repeats.append(dict(source_id=source, row_id=row['row_id'], exact_embedding=identical,
                            maximum_absolute_delta_reported_by_kaggle=delta))
    assert result['anchor_all_exact'] is all(row['exact_embedding'] for row in repeats)
    return dict(status='VERIFIED_BOUND_CLEAN_CLAP', n_sources=len(rows), model_calls=result['model_calls'],
                anchor_all_exact=result['anchor_all_exact'], anchor_repeats=repeats,
                reference_result=spec['reference_result'], numerical_source_hashes=spec['numerical_source_hashes'],
                embedding_dimension=512, fad_computed=False,
                rows_validation='collected_jsonl' if rows_path.exists() else 'producer_serialization_hash_from_bound_result')


def diagnostic_summary(spec, result):
    for key in ['diagnostic_result', 'request_sha256', 'seed', 'bootstrap_draws', 'arms']:
        assert result[key] == spec[key]
    assert result['audio_reads'] == result['model_calls'] == result['scorer_calls'] == 0
    assert not any(result[key] for key in ['gain_fit', 'alignment_applied', 'selection_performed'])
    original = local_original(spec['diagnostic_result'])
    assert original['status'] == 'COMPLETE' and not original['failures']
    assert original['request_sha256'] == spec['request_sha256']
    assert original['split_lock_sha256'] == spec['split_lock_sha256']
    assert result['original_rows'] == original['rows']
    items = {item['row_id']: item for item in spec['items']}
    originals = {(row['row_id'], row['arm']): row for row in original['rows']}
    assert len(originals) == len(original['rows']) == result['n_rows']
    assert originals.keys() == {(row_id, arm) for row_id in items for arm in spec['arms']}
    for (row_id, arm), row in originals.items():
        item = items[row_id]
        assert row['source_id'] == item['source_id'] and row['audio_pin'] == item['arms'][arm]
        assert row['reference_record'] == item['reference_record']
    sources = sorted({item['source_id'] for item in items.values()})
    assert result['n_sources'] == len(sources)
    strata = [('all', 'all')] + [('group', group) for group in spec['groups']] + [('source', source) for source in sources]
    metrics = {'peak', 'rms_ratio_to_C', 'lag_samples', 'absolute_lag_samples', 'correlation_at_peak',
               'full_scale_fraction', 'out_of_range_fraction'}
    assert result['metric_definitions'].keys() == metrics
    key = lambda r: (r['arm'], r['metric'], r['stratum_kind'], r['stratum'])
    tables = {key(row): row for row in result['tables']}
    assert len(tables) == len(result['tables'])
    assert tables.keys() == {(arm, metric, kind, label) for arm in spec['arms'] for metric in metrics for kind, label in strata}
    source_rows = {}
    for row in result['source_rows']:
        source_key = key(row) + (row['source_id'],)
        assert key(row) in tables and source_key not in source_rows
        assert len(row['variant_ids']) == len(set(row['variant_ids']))
        assert all(items[r]['source_id'] == row['source_id'] for r in row['variant_ids'])
        assert math.isfinite(row['mean'])
        source_rows[source_key] = row
    for table_key, row in tables.items():
        kind, label = row['stratum_kind'], row['stratum']
        eligible = {r for r, item in items.items() if kind == 'all' or
                    (label in item['groups'] if kind == 'group' else item['source_id'] == label)}
        selected = [r for k, r in source_rows.items() if k[:-1] == table_key]
        valid = [variant for r in selected for variant in r['variant_ids']]
        missing = row['missing']
        assert len(valid) == len(set(valid)) == row['n_pairs']
        assert len(missing) == len(set(missing)) and not set(valid) & set(missing)
        assert set(valid) | set(missing) == eligible and row['eligible_pairs'] == len(eligible)
        assert row['n_sources'] == len(selected) == len(row['source_ids'])
        assert set(row['source_ids']) == {r['source_id'] for r in selected}
        if row['n_sources']:
            assert math.isfinite(row['mean'])
        else:
            assert row['mean'] is None
        if row['n_sources'] >= 2:
            assert row['status'] == 'EXPLORATORY_SOURCE_BOOTSTRAP' and row['undefined_bootstrap_draws'] == 0
            assert len(row['ci95']) == 2 and all(math.isfinite(v) for v in row['ci95'])
            assert row['ci95'][0] <= row['ci95'][1]
        else:
            assert row['ci95'] is None and row['undefined_bootstrap_draws'] is None
            assert row['status'] == ('POINT_ONLY_ONE_SOURCE' if row['n_sources'] else 'NO_VALID_SOURCES')
    expected_flags = {}
    for row_key, row in originals.items():
        diagnostic = row['diagnostics']
        reasons = [flag for flag in ['weak_peak', 'peak_at_search_boundary', 'polarity_inverted_peak'] if diagnostic['lag'].get(flag)]
        if diagnostic['out_of_range_fraction'] > 0:
            reasons.append('out_of_range_samples_present')
        if reasons:
            expected_flags[row_key] = reasons
    flags = {(row['row_id'], row['arm']): row for row in result['flagged_rows']}
    assert len(flags) == len(result['flagged_rows']) and flags.keys() == expected_flags.keys()
    for row_key, row in flags.items():
        assert row['reasons'] == expected_flags[row_key]
        assert row['diagnostics'] == originals[row_key]['diagnostics']
        assert row['source_id'] == originals[row_key]['source_id']
    extreme_keys = set()
    for row in result['extremes']:
        row_key = row['row_id'], row['arm']
        unique = row_key + (row['ranking'],)
        assert unique not in extreme_keys
        extreme_keys.add(unique)
        assert row['ranking'] in ['absolute_lag_samples', 'rms_ratio_to_C']
        assert row['diagnostics'] == originals[row_key]['diagnostics']
        assert row['source_id'] == originals[row_key]['source_id']
        assert math.isfinite(row['value']) and math.isfinite(row['ranking_value'])
    return dict(status='VERIFIED_BOUND_DIAGNOSTIC_SUMMARIES', n_rows=len(originals), n_sources=len(sources),
                tables=len(tables), source_rows=len(source_rows), flagged_rows=len(flags),
                diagnostic_result=spec['diagnostic_result'], alignment_or_gain_applied=False)


def verify(job):
    folder, manifest, spec, path, result = load(job)
    if 'reference_result' in spec and 'anchor_policy' in spec:
        receipt = clean_clap(folder, spec, result)
    elif 'diagnostic_result' in spec:
        receipt = diagnostic_summary(spec, result)
    else:
        raise AssertionError('Unknown supplement')
    receipt.update(verified_utc=datetime.now(timezone.utc).isoformat(), kernel_ref=manifest['kernel_ref'],
                   version=manifest['version'], submission_commit=manifest['submission_commit'],
                   result_sha256=sha(path.read_bytes()), worker_wall_s=result['wall_s'],
                   local_audio_model_or_statistical_execution=False, gate_eligible=False)
    target = Path('outputs/lanes/c3/provenance') / (job + '_verified.json')
    target.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('job')
    verify(parser.parse_args().job)
