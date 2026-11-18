"""Verify K2/K3 owner aggregate metadata, without recomputing statistics."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path[:0] = ['scripts/v25', 'scripts/v24']
from prepare_t0 import unpack


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('item', choices=['k2', 'k3'])
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    folder = Path('outputs/v25/jobs') / f'v26-{args.item}-owner-aggregate-r1'
    manifest = read(folder / 'manifest.json')
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc']
    assert manifest['private_verified'] and manifest['account'] == 'aajayagh'
    assert sha(folder / 'run.py') == manifest['script_sha256']
    launch = subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(folder / 'run.py')])
    assert hashlib.sha256(launch).hexdigest() == manifest['script_sha256']
    bundle = unpack(folder / 'run.py'); spec = bundle['spec']
    assert spec['item'] == args.item and spec['account'] == manifest['account']
    assert {n: hashlib.sha256(v.encode()).hexdigest() for n, v in bundle['files'].items()} == manifest['source_hashes']
    for name, digest in spec['contract_source_hashes'].items():
        assert manifest['source_hashes'][name] == digest
    for pin in manifest['inputs']:
        path = Path(pin['ref'])
        if path.exists() and sha(path) == pin['sha256']:
            continue
        prior = subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(path)])
        assert hashlib.sha256(prior).hexdigest() == pin['sha256'], str(path)
    for pin in manifest['outputs']:
        assert sha(pin['path']) == pin['sha256']
        assert Path(pin['path']).stat().st_size == pin['bytes']
    base = folder / 'collected'
    result_path = base / manifest['result_path']; result = read(result_path)
    assert any(p['path'] == str(result_path) for p in manifest['outputs'])
    skipped, checked = [], 0
    for pin in result['files']:
        path = base / pin['path']
        if not path.exists():
            assert path.suffix == '.png', str(path)
            skipped.append(pin)
            continue
        assert sha(path) == pin['sha256'] and path.stat().st_size == pin['bytes']
        checked += 1
    original = read(base / 'heldout-finish/result.json')
    assert all(result[k] == value for k, value in original.items() if k != 'wall_s')
    cohort_path = Path('outputs/v26/cohorts') / f'{args.item}_train64.json'
    cohort = read(cohort_path); ids = cohort['source_ids'][8:]
    assert len(ids) == len(set(ids)) == 56
    assert result['source_ids'] == spec['source_ids'] == ids
    assert result['all_source_ids'] == spec['analysis_source_ids'] == cohort['source_ids']
    assert result['selection_source_ids'] == cohort['source_ids'][:8]
    assert not set(ids).intersection(result['selection_source_ids'])
    assert result['cohort_sha256'] == spec['cohort_sha256'] == sha(cohort_path)
    assert result['status'] == 'COMPLETE_HELDOUT_SCALE_VERDICT'
    assert result['item'] == args.item and result['n_sources'] == 56
    assert result['verdict'] == result['decision']['verdict']
    assert result['bootstrap_draws'] == 10000 and result['seed'] == 20261117
    assert result['raw_decides'] and result['official_split'] == 'train'
    assert result['fresh_test_accessed'] is False and result['embedding_transport'] is False
    assert result['owner'] == result['provenance']['owner'] == 'aajayagh'
    assert result['provenance']['data_transfer'] is False
    for key in ['pilot_gate_sha256', 'evaluator_binding']:
        assert result[key] == spec[key]
    choice = spec['pilot_gate']['decision']
    assert result['chosen'] == choice['chosen_on_selection']
    assert result['baseline'] == choice['baseline']
    scalar = read(base / 'heldout-scalars/result.json')
    assert scalar['source_ids'] == ids and scalar['n_sources'] == 56
    assert scalar['status'] == 'COMPLETE_HELDOUT_SCALAR_EVIDENCE'
    support = 'full' if args.item == 'k3' else 'common'
    target = 'last3' if args.item == 'k3' else 'whole'
    assert scalar['target'] == target and scalar['decision_support'] == support
    for alignment, regions in result['primary_scalars'].items():
        assert alignment in ['raw', 'aligned'] and set(regions) == {target, 'whole'}
        for region, metrics in regions.items():
            for metric, row in metrics.items():
                assert row['source_ids'] == ids and row['unit'] == 'source'
                assert row['n'] + len(row['missing_sources']) == 56
                assert row['support_id'] == support and row['region'] == region
                assert row['metric'] == metric and row['aligned'] == (alignment == 'aligned')
                assert row['bootstrap_draws'] == 10000 and row['seed'] == 20261117
                assert row['contrast'] == result['chosen'] + '-' + result['baseline']
    indices = set(); draws = []
    for part in range(10):
        block = read(base / f'heldout-owner-aggregate/fad-{part}-result.json')
        table = base / f'heldout-owner-aggregate/fad-{part}-draws.jsonl'
        assert sha(table) == block['draw_table_sha256']
        assert block['part'] == part and block['start'] == 1000 * part and block['stop'] == 1000 * (part + 1)
        assert block['draws'] == 10000 and block['seed'] == 20261117 and block['n_sources'] == 56
        assert block['engine'] == 'pinned_reference'
        for key in ['item', 'chosen', 'baseline', 'source_ids', 'selection_source_ids', 'cohort_sha256', 'pilot_gate_sha256', 'evaluator_binding']:
            assert block[key] == result[key]
        indices.add(block['indices_sha256'])
        draws.extend(json.loads(line)['draw'] for line in table.read_text().splitlines())
    assert len(indices) == 1 and draws == list(range(10000))
    for fad in result['fad'].values():
        assert fad['indices_sha256'] in indices and fad['n'] == 56
        assert fad['draws'] == 10000 and fad['seed'] == 20261117 and fad['engine'] == 'pinned_reference'
    assert result['runtime']['source_ids'] == ids and result['runtime']['selection8_excluded']
    if args.item == 'k3':
        assert result['common_diagnostics'] == spec['common_diagnostics']
        assert result['common_diagnostics']['status'] == 'INCOMPLETE_COMMON_AGGREGATION'
        assert result['common_diagnostics']['preserved_p0']['recompute'] is False
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), job=manifest['kernel_ref'],
        status='VERIFIED_HELDOUT_SCALE_AGGREGATE', result_sha256=sha(result_path),
        output_hashes=len(manifest['outputs']), result_metadata_pins=checked,
        uncollected_plot_pins=skipped, submission_commit=manifest['submission_commit'],
        scientific_compute_local=False, bootstrap_recomputed=False,
        **{k: result[k] for k in ['source_ids', 'selection_source_ids', 'verdict', 'decision',
            'aligned_sensitivity', 'primary_scalars', 'fad', 'runtime']})
    path = Path('outputs/v29/provenance') / f'{args.item}_scale_verdict_verified.json'
    assert not path.exists(), 'Preserve the existing independent receipt'
    path.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(dict(receipt=str(path), verdict=result['verdict'], output_hashes=len(manifest['outputs']))))


if __name__ == '__main__':
    main()
