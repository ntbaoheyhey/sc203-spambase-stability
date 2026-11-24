"""Check full K7 owner-aggregate metadata without recalculating statistics."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path[:0] = ['scripts/v25', 'scripts/v24', 'scripts/v28']
from prepare_t0 import unpack
from k7_scale_plan import scale_plan


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--latent', action='store_true')
    parser.add_argument('--job')
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    prefix, item = ('v26-k7-latent', 'k7b') if args.latent else ('v26-k7', 'k7')
    job = args.job or prefix + '-owner-aggregate-r1'
    assert job in [prefix + '-owner-aggregate-r1', prefix + '-owner-aggregate-r2']
    folder = Path('outputs/v25/jobs') / job
    manifest = read(folder / 'manifest.json')
    assert manifest['status'] == 'COMPLETE' and manifest['end_utc'] and manifest['private_verified']
    assert sha(folder / 'run.py') == manifest['script_sha256']
    submitted = subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(folder / 'run.py')])
    assert hashlib.sha256(submitted).hexdigest() == manifest['script_sha256']
    bundle = unpack(folder / 'run.py'); spec = bundle['spec']
    assert {n: hashlib.sha256(s.encode()).hexdigest() for n, s in bundle['files'].items()} == manifest['source_hashes']
    assert all(manifest['source_hashes'][n] == d for n, d in spec['contract_source_hashes'].items())
    for pin in manifest['inputs']:
        path = Path(pin['ref'])
        if path.exists() and sha(path) == pin['sha256']:
            continue
        submitted = subprocess.check_output(['git', 'show', manifest['submission_commit'] + ':' + str(path)])
        assert hashlib.sha256(submitted).hexdigest() == pin['sha256'], str(path)
    for pin in manifest['outputs']:
        assert sha(pin['path']) == pin['sha256'] and Path(pin['path']).stat().st_size == pin['bytes']
    cp = Path('outputs/v26/cohorts/k7_train64.json'); cohort = read(cp)
    plan = scale_plan(cohort, spec['pilot_gate'], 0)
    ids = plan['confirmation_source_ids']
    assert spec['source_ids'] == ids and len(ids) == len(set(ids)) == 56
    assert spec['item'] == item and spec['cohort'] == cohort and spec['cohort_sha256'] == sha(cp)
    assert spec['account'] == spec['pilot_owner'] == manifest['account']
    assert spec['source_acceptance']['statistical_sources_unchanged']
    assert spec['source_acceptance']['metrics_recomputed_locally'] is False
    assert len(spec['parts']) == 64
    if spec.get('same_owner_mount_remedy'):
        from prepare_k7_score_bundles import bundle_route
        mounts, _ = bundle_route(args.latent, spec['parts'])
        assert spec['same_owner_mount_remedy'] == 1 and spec['score_bundles'] == mounts
        metadata = read(folder / 'kernel-metadata.json')
        assert metadata['kernel_sources'] == [p['ref'] for p in mounts]
        assert '    verify_mounts(b["spec"])\n' in (folder / 'run.py').read_text()
    assert [p['source_id'] for p in spec['parts']] == cohort['source_ids']
    for pin in spec['parts']:
        assert pin['ref'].startswith(manifest['account'] + '/sc203-')
        job = pin['ref'].split('/')[1].removeprefix('sc203-')
        proof = read(Path('outputs/v29/provenance/k7_collections') / (job + '.json'))
        assert proof['source_ids'] == [pin['source_id']] and proof['result_sha256'] == pin['sha256']
    base = folder / 'collected'; rp = base / manifest['result_path']; result = read(rp)
    assert any(p['path'] == str(rp) for p in manifest['outputs'])
    for pin in result['files']:
        path = base / pin['path']
        assert sha(path) == pin['sha256'] and path.stat().st_size == pin['bytes']
    finish = read(base / 'k7-scale-finish/result.json')
    assert all(result[k] == value for k, value in finish.items() if k != 'wall_s')
    assert result['status'] == 'COMPLETE_K7_SCALE_VERDICT' and result['item'] == item
    assert result['source_ids'] == ids and result['all_source_ids'] == cohort['source_ids']
    assert result['selection_source_ids'] == cohort['source_ids'][:8]
    assert not set(result['selection_source_ids']).intersection(ids)
    assert result['n_sources'] == 56 and result['verdict'] == result['decision']['verdict']
    assert result['verdict'] in ['WIN', 'NULL', 'INCONCLUSIVE'] and result['raw_decides']
    assert result['bootstrap_draws'] == 10000 and result['seed'] == 20261117
    assert result['official_split'] == 'train' and result['fresh_test_accessed'] is False
    assert result['natural_contiguous_90s'] is False and result['embedding_transport'] is False
    assert result['owner'] == result['provenance']['owner'] == manifest['account']
    assert result['provenance']['embedding_transport'] is False
    assert result['provenance']['score_parts'] == spec['parts']
    assert result['scoring_profile'] == spec['scoring_profile'] == 'decision'
    for key in ['cohort_sha256', 'pilot_gate_sha256', 'evaluator_binding']:
        assert result[key] == spec[key]
    for key in ['chosen', 'baseline']:
        assert result[key] == plan[key]
    scalar = read(base / 'k7-scale-scalars/result.json')
    assert scalar['status'] == 'COMPLETE_K7_SCALE_SCALARS' and scalar['source_ids'] == ids
    assert scalar['target'] == 'blend_mean' and scalar['support_frames'] == 3966960
    assert read(base / 'k7-scale-scalars/primary-scalars.json') == result['primary_scalars']
    assert read(base / 'k7-scale-scalars/inference-runtime.json') == result['runtime']
    regions = {'whole', 'blend_mean', *(f'blend_{i:02d}' for i in range(9))}
    for alignment, rows in result['primary_scalars'].items():
        assert alignment in ['raw', 'aligned'] and set(rows) == regions
        for region, metrics in rows.items():
            for metric, row in metrics.items():
                assert row['source_ids'] == ids and row['n'] + len(row['missing_sources']) == 56
                assert row['region'] == region and row['metric'] == metric
                assert row['aligned'] == (alignment == 'aligned')
                assert row['contrast'] == plan['chosen'] + '-' + plan['baseline']
                assert row['support_frames'] == 3966960 and row['unit'] == 'source'
                assert row['bootstrap_draws'] == 10000 and row['seed'] == 20261117
    indices, embeddings = set(), set()
    for part in range(10):
        block = read(base / f'k7-owner-aggregate/fad-{part}-result.json')
        table = base / f'k7-owner-aggregate/fad-{part}-draws.jsonl'
        assert sha(table) == block['draw_table_sha256']
        assert block['part'] == part and block['start'] == 1000 * part and block['stop'] == 1000 * (part + 1)
        assert block['draws'] == 10000 and block['seed'] == 20261117 and block['n_sources'] == 56
        assert block['engine'] == 'pinned_reference' and block['status'] == 'COMPLETE_K7_SCALE_FAD_SHARD'
        for key in ['item', 'chosen', 'baseline', 'source_ids', 'selection_source_ids',
                    'cohort_sha256', 'pilot_gate_sha256', 'evaluator_binding']:
            assert block[key] == result[key]
        assert [json.loads(line)['draw'] for line in table.read_text().splitlines()] == list(range(block['start'], block['stop']))
        indices.add(block['indices_sha256']); embeddings.add(block['embeddings_sha256'])
    assert len(indices) == len(embeddings) == 1
    for row in result['fad'].values():
        assert row['indices_sha256'] in indices and row['n'] == 56 and row['draws'] == 10000
        assert row['seed'] == 20261117 and row['engine'] == 'pinned_reference'
    assert result['runtime']['source_ids'] == ids and result['runtime']['selection8_excluded']
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(), status='VERIFIED_K7_OWNER_SCALE_AGGREGATE',
        ref=manifest['kernel_ref'], submission_commit=manifest['submission_commit'],
        result_sha256=sha(rp), output_hashes=len(manifest['outputs']), result_file_hashes=len(result['files']),
        cohort_sha256=sha(cp), scientific_compute_local=False, bootstrap_recomputed=False,
        embedding_transport=False, claim_scope='Locked concatenation proxy only; not natural full-song generality',
        **{k: result[k] for k in ['source_ids', 'selection_source_ids', 'verdict', 'decision',
                                 'aligned_sensitivity', 'primary_scalars', 'fad', 'runtime']})
    path = Path('outputs/v29/provenance') / (item + '_scale_verdict_verified.json')
    assert not path.exists(), 'Preserve the existing independent receipt'
    path.write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(dict(receipt=str(path), verdict=result['verdict'], output_hashes=len(manifest['outputs']))))


if __name__ == '__main__':
    main()
