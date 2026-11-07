"""Audit the CP3 evidence without creating a v5 held-out authorization lock."""

import argparse
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path('scripts/v5')))
from lock_cp3 import audit
from sonic_panel.b2 import record_key
from sonic_refine.common import canonical, now, read_json, read_jsonl, sha, write_json

ROOT = Path('outputs/v5_panel_20261106T025157Z')


def main(out):
    if (out / 'f1-lock.json').exists():
        raise ValueError('Preserve existing F1 lock')
    core = audit(ROOT)
    assert core['status'] == 'verified_no_selection' and core['selected'] == []
    assert not (ROOT / 'b2/cp3-lock.json').exists(), 'Old autonomous CP3 lock must not authorize B3 under v7b'
    active = read_json(ROOT / 'b2/active-run.json')
    carry = read_json(Path(active['evidence']) / 'b2-carry.json')
    ledger = read_json(ROOT / 'b2/budget-ledger.json')
    original = read_json(ledger['source_ledger'])
    assert sha(ledger['source_ledger']) == ledger['source_ledger_sha256']
    total = original['charged_t4_hours'] + sum(x['charged_t4_hours'] for x in ledger['attempts'].values())
    assert abs(total - ledger['charged_t4_hours']) < 1e-9 and total <= 36
    all_records, registries = [], {}
    for attempt in sorted({r['attempt_id'] for r in carry['records']}):
        evidence = Path(ledger['attempts'][attempt]['evidence'])
        for worker in range(2):
            path = evidence / f'worker-{worker}/registry.jsonl'
            if not path.exists():
                continue
            records = read_jsonl(path)
            registries[str(path)] = {'sha256': sha(path), 'rows': len(records)}
            all_records.extend(records)
    assert len(all_records) == 3264 and len({record_key(r) for r in all_records}) == 3264
    assert sorted(all_records, key=record_key) == sorted(carry['records'], key=record_key)
    supplemental = []
    folder = out / 'blend-a1'
    evidence = folder / 'download' / folder / 'result'
    proof = read_json(out / 'blend-verification.json')
    assert proof['status'] == 'verified' and proof['n_blends'] == 384
    assert sha(evidence / 'summary.json') == proof['summary_sha256']
    assert sha(folder / 'spec.json') == proof['spec_sha256'] == sha(evidence / 'spec.json')
    accounting = read_json(folder / 'accounting.json')
    assert accounting['budget_charged'] and accounting['entry'] == ledger['attempts']['v7b-blend-a1']
    assert sha(evidence / 'session.json') == accounting['entry']['session_sha256']
    for name, expected in proof['files'].items():
        assert sha(evidence / name) == expected
    for record in read_json(evidence / 'summary.json')['records']:
        path = evidence / ('alpha_' + str(record['alpha'])) / (record['id'] + '.json')
        supplemental.append({'run_id': 'F1_blend_' + str(record['alpha']), 'source_id': record['source_id'],
                             'id': record['id'], 'role': 'validation_metric_only', 'receipt': str(path),
                             'receipt_sha256': sha(path), 'spec_sha256': record['spec_sha256'],
                             'status': 'verified', 'inference_run': False})
    registry_path = out / 'registry-f1.jsonl'
    if registry_path.exists():
        assert read_jsonl(registry_path) == supplemental
    else:
        with registry_path.open('x') as stream:
            for row in supplemental:
                stream.write(canonical(row) + '\n')
    registries[str(registry_path)] = {'sha256': sha(registry_path), 'rows': 384}
    with (out / 'comparisons.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 48 * 2 * 6
    assert len({(r['config'], r['reference'], r['metric']) for r in rows}) == 576
    comparisons = read_json(out / 'comparisons.json')
    assert len(comparisons['comparisons']) == 48
    assert comparisons['input_identity']['carry_sha256'] == core['b2_carry_sha256']
    inputs = read_json(out / 'comparison-inputs.json')
    method = read_json(out / 'method-lock.json')
    assert comparisons['input_identity'] == inputs
    assert sha(method['method']) == method['method_sha256'] == inputs['method_sha256']
    assert sha(out / 'user-request.md') == method['user_request_sha256']
    assert sha('scripts/v7b/analyze_f1.py') == inputs['script_sha256']
    assert sha('src/sonic_panel/v7b_analysis.py') == inputs['statistics_source_sha256']
    assert sha(ROOT / 'b1/verification.json') == inputs['b1_verification_sha256']
    assert comparisons['n_configurations_winning_at_least_two_reference_metrics'] == 0
    before = read_json(out / 'importance-serialization-before.json')
    after = read_json(out / 'importance-serialization-after.json')
    assert after['bootstrap_files_unchanged'] and after['before_sha256'] == sha(out / 'importance-serialization-before.json')
    assert after['summary_sha256'] == core['analysis_sha256']
    for path, expected in before['bootstrap_files'].items():
        assert sha(path) == expected
    review = read_json(out / 'pdf-review.json')
    assert review['status'] == 'passed' and review['all_pages_visually_reviewed']
    assert review['page_count'] == 7 and review['pdf_sha256'] == sha(out / 'SC203_v7b_F1.pdf')
    for name, expected in review['attachment_sha256'].items():
        assert sha(out / name) == expected
    for name, expected in review['rendered_page_sha256'].items():
        assert sha(out / name) == expected
    files = {str(path): sha(path) for path in [
        out / name for name in ['comparisons.json', 'comparisons.csv', 'subgroups.json', 'correlations.json',
                               'blends.json', 'blend-verification.json', 'blend-endpoint-hashes.json', 'numerical-a5.json',
                               'importance-consistency.json', 'importance-serialization-before.json',
                               'importance-serialization-after.json', 'F1_PACKAGE.md',
                               'blend-curves.png', 'importance-practical.png', 'metric-correlations.png',
                               'SC203_v7b_F1.pdf', 'pdf-review.json', 'statistics-tests.log', 'final-tests.log',
                               'comparison-inputs.json', 'method-lock.json', 'user-request.md',
                               'blend-a1/spec.json', 'blend-a1/accounting.json', 'blend-a1/identity-verified.json',
                               'blend-a1/quota-before.json', 'blend-a1/quota-after.json']
    ]}
    files.update({str(evidence / name): sha(evidence / name) for name in ['session.json', 'summary.json', 'spec.json']})
    files.update({str(path): sha(path) for path in Path('scripts/v7b').glob('*.py')})
    files.update({str(path): sha(path) for path in [Path('src/sonic_panel/v7b_analysis.py'),
                  Path('docs/v5/F1_METHOD_v7b.md'), Path('docs/v5/AMENDMENTS.md'),
                  ROOT / 'b2/budget-ledger.json', ROOT / 'b2/analysis/summary.json']})
    files.update({str(path): sha(path) for path in (out / 'fad-bootstrap').rglob('*') if path.is_file()})
    files.update({str(path): sha(path) for path in (out / 'local-blends').glob('*.json')})
    write_json(out / 'registry-check.json', {'utc': now(), 'status': 'clean', 'registries': registries,
               'sweep_rows': 3264, 'supplemental_metric_rows': 384,
               'scope': 'All six B2 shard registries plus supplemental F1 validation metric registry',
               'all_sweep_rows_equal_verified_carry': True})
    files[str(out / 'registry-check.json')] = sha(out / 'registry-check.json')
    files[str(registry_path)] = sha(registry_path)
    write_json(out / 'SHA256SUMS.json', {'utc': now(), 'files': files})
    for path, expected in files.items():
        assert sha(path) == expected
    lock = {**core, 'utc': now(), 'checkpoint': 'F1', 'status': 'verified_waiting_F1_OK',
            'authorization': 'User v7b section 2.7 and amendment A11 require manual F1: OK; no F2/B3 authorization',
            'heldout_authorized': False, 'selected': [], 'charged_t4_hours': ledger['charged_t4_hours'],
            'phase_cap_t4_hours': 36, 'supplemental_manifest_sha256': sha(out / 'SHA256SUMS.json'),
            'registry_check_sha256': sha(out / 'registry-check.json')}
    write_json(out / 'f1-lock.json', lock)
    print({'status': lock['status'], 'selected': [], 'sha256': sha(out / 'f1-lock.json'), 'files_hashed': len(files)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    main(parser.parse_args().out)
