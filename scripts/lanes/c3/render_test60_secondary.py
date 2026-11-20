"""Validate and render saved Kaggle comparisons; no local scientific arithmetic."""
from collections import Counter
import gzip
import hashlib
import json
import subprocess
from guard_c3 import ROOT, guard
from render_followups import verified


def main():
    guard()
    proofs = []
    pending = []
    counts = Counter()
    for folder in sorted((ROOT/'outputs/lanes/c3/jobs').glob('c3-test60-secondary-*-r1')):
        got = verified(folder.name)
        if got is None:
            pending.append(folder.name)
            continue
        result, proof = got
        manifest = json.loads((folder/'manifest.json').read_text())
        for ref, digest in manifest['source_hashes'].items():
            raw = subprocess.check_output(['git','show',manifest['submission_commit']+':'+ref],cwd=ROOT)
            assert hashlib.sha256(raw).hexdigest() == digest, ref
        assert hashlib.sha256((folder/'run.py').read_bytes()).hexdigest() == manifest['script_sha256']
        packed = (folder/'payload.json.gz').read_bytes()
        packed_ref = (folder/'payload.json.gz').relative_to(ROOT).as_posix()
        assert packed == subprocess.check_output(['git','show',manifest['submission_commit']+':'+packed_ref],cwd=ROOT)
        payload = json.loads(gzip.decompress(packed))
        assert result['status'] == 'COMPLETE_C3_TEST60_SECONDARY_VERIFICATION'
        assert result['compute_location'] == 'Kaggle' and not result['c1_analysis_imported']
        assert result['no_tuning'] and not result['official_test_outside_subset_accessed']
        assert not result['waveform_metrics_recomputed'] and not result['verdict_changed']
        assert result['kind'] == payload['kind'] and result['separator'] == payload['separator']
        assert result['rows'] == len(payload['rows']) and result['tables'] == len(payload['tables'])
        assert result['leakage_tables'] == len(payload.get('leakage_tables',[]))
        rows = []
        for part in result['comparison_partitions']:
            path = folder/'collected'/manifest['result_path']
            path = path.parent/part['path']
            raw = path.read_bytes()
            assert hashlib.sha256(raw).hexdigest() == part['sha256']
            assert part['start'] == len(rows)
            loaded = json.loads(raw)
            assert len(loaded) == part['count']
            rows.extend(loaded)
        assert len(rows) == result['tables']+result['leakage_tables']
        actual_counts = dict(Counter(r['status'] for r in rows))
        assert actual_counts == result['counts']
        assert dict(Counter(r['recomputed']['status'] for r in rows)) == result['missingness_statuses']
        assert all(r['missingness_match'] for r in rows) == result['all_missingness_match']
        domains = {'table_index': set(), 'leakage_table_index': set()}
        for row in rows:
            selector = row['selector']
            key = 'table_index' if 'table_index' in selector else 'leakage_table_index'
            index = selector[key]
            assert index not in domains[key]
            domains[key].add(index)
            target = payload['tables' if key == 'table_index' else 'leakage_tables'][index]
            assert all(target[k] == v for k,v in selector.items() if k != key)
        assert domains['table_index'] == set(range(result['tables']))
        assert domains['leakage_table_index'] == set(range(result['leakage_tables']))
        proof.update(kind=result['kind'],separator=result['separator'],counts=actual_counts,
            tables=result['tables'],leakage_tables=result['leakage_tables'],rows=result['rows'],
            partition_hashes_checked=result['comparison_partitions'],
            all_missingness_match=result['all_missingness_match'],
            missingness_statuses=result['missingness_statuses'],
            arithmetic_failures=result['arithmetic_failures'],
            input_region_missing=result['input_region_missing'],
            source_hashes_checked=manifest['source_hashes'])
        proofs.append(proof)
        counts.update(actual_counts)
    assert len(proofs)+len(pending) == 8
    clean = all(set(p['counts']) <= {'MATCH_INDEPENDENT','MATCH_WITHIN_MC'} and
        p['all_missingness_match'] and not p['arithmetic_failures'] for p in proofs)
    receipt = dict(results=proofs,pending_jobs=pending,counts=dict(counts),
        available_results_pass=clean,all_eight_jobs_verified=len(proofs)==8 and clean,
        scientific_arithmetic_executed_locally=False,waveform_metrics_recomputed=False,
        changed_verdict=False,changed_tolerance=False)
    lines = ['# Released test60 secondary verification','',
        'Authorization remains C1-006 VERDICT for independent verification only. No tuning or F8 extension.',
        'All scientific calculations ran on Kaggle using committed C3 code. Local validation checks source/input/output hashes, partition coverage and saved comparison flags.',
        '', '| Package | Table comparisons | Leakage comparisons | Status counts |',
        '|---|---:|---:|---|']
    for p in proofs:
        lines.append(f"| {p['kind']}/{p['separator']} | {p['tables']} | {p['leakage_tables']} | {p['counts']} |")
    lines += ['',f'Available packages: {len(proofs)}/8. Saved comparison counts: {dict(counts)}.',
        f'Available results pass: {clean}. All eight packages verified: {receipt["all_eight_jobs_verified"]}.',
        'Coverage includes the saved vocal/no-vocal classes, six groups plus ALL, raw/aligned and whole/head/tail domains for each completed package. Missing and all-NA endpoints retain their original semantics; agreement does not turn unavailable measurements into observations.',
        'These are aggregate and saved-row arithmetic checks. Waveform-to-metric validity, causal attribution, human perceptual validity and equivalence are not established.',
        '', '## Pending packages','']
    lines += ['- '+name for name in pending] or ['None.']
    lines += ['', '## Evidence','']
    lines += [f"- {p['result_path']}; SHA256 {p['result_sha256']}; submission {p['submission_commit']}." for p in proofs]
    (ROOT/'docs/lanes/c3/TEST60_SECONDARY_VERIFICATION.md').write_text('\n'.join(lines)+'\n')
    (ROOT/'outputs/lanes/c3/provenance/test60_secondary_verified.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(dict(packages=len(proofs),pending=len(pending),counts=dict(counts),available_results_pass=clean)))


if __name__ == '__main__':
    main()
