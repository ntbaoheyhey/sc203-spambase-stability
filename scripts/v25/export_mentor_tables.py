"""Package hash-verified W2 tables and explicit gaps; no scientific computation."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path

from prepare_ear_pair import verified, sha
from prepare_t0 import unpack

ARMS = ('X', 'V', 'Cv', 'S')
EARS = ('primary_DSP', 'ViSQOL_shared_headroom')
PRESENCE_FIELDS = (
    'item_id', 'source_id', 'version', 'code', 'ear', 'score', 'present',
    'severity', 'threshold_exceeded', 'ear_severity', 'pair_validated',
    'agreement_pass', 'eligible', 'vocal_class', 'input_group', 'threshold',
    'validation_sha256',
)
SHEET_FIELDS = (
    'item_id', 'source_id', 'code', 'labelled_input_degradation',
    'input_codes_present', 'output_codes_present', 'V_present', 'Cv_present',
    'attribution', 'wrapper_attribution', 'wrapper_reason', 'label_mapping_scope',
)


def embedded(bundle, pin):
    assert pin.get('embedded') is True
    data = bundle['files'][pin['filename']]
    assert hashlib.sha256(data.encode()).hexdigest() == pin['sha256']
    return data


def validate_rows(presence, sheet, sample, code):
    wanted = {(item, arm, ear) for item in sample for arm in ARMS for ear in EARS}
    keys = [(r['item_id'], r['version'], r['ear']) for r in presence]
    assert len(keys) == len(set(keys)) and set(keys) == wanted
    assert len(sheet) == len(sample) and {r['item_id'] for r in sheet} == set(sample)
    assert all(r['source_id'] == sample[r['item_id']]['source_id'] and r['code'] == code
               for r in presence + sheet)
    table = {k: r for k, r in zip(keys, presence)}
    for item in sample:
        for arm in ARMS:
            values = [table[item, arm, ear]['present'] for ear in EARS]
            assert values[0] in ('0', '1', 'NA') and values[0] == values[1]
    fields = {'X': 'input_codes_present', 'V': 'V_present',
              'Cv': 'Cv_present', 'S': 'output_codes_present'}
    assert all(r[field] == table[r['item_id'], arm, EARS[0]]['present']
               for r in sheet for arm, field in fields.items())


def csv_text(fields, rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
    data = stream.getvalue()
    assert len(data.encode()) < 5_000_000, 'Large artifacts must remain remote'
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--w4-job', required=True)
    parser.add_argument('--freeze', default='outputs/v25/provenance/m1_freeze.json')
    args = parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    delivery = Path('outputs/v25/provenance/r1_delivery.json')
    assert not delivery.exists() or not json.loads(delivery.read_text()).get('delivered'), \
        'After R1 delivery, use a dated addendum instead of rewriting these tables'
    freeze_path = Path(args.freeze)
    freeze = json.loads(freeze_path.read_text())
    assert freeze['milestone'] == 'M1' and freeze['frozen'] is True
    adopted = set(freeze['adopted_pairs'])
    assert len(adopted) == len(freeze['adopted_pairs'])
    result_path, manifest, result = verified(args.w4_job, 'w4/result.json')
    assert result['status'] == 'COMPLETE_W4_TAXONOMY'
    assert result['official_split'] == 'test_description_only'
    assert not result['threshold_fitting'] and not result['method_selection']
    package_path = Path('outputs/v25/jobs') / args.w4_job / 'run.py'
    assert sha(package_path) == manifest['script_sha256']
    bundle = unpack(package_path)
    spec = bundle['spec']
    sample = {r['sample_id']: r for r in spec['sample']}
    assert len(sample) == len({r['source_id'] for r in sample.values()}) == 192
    sample_path = Path('outputs/v25/sample_192.csv')
    assert sha(sample_path) == spec['sample_sha256'] == result['sample_sha256']
    with sample_path.open(newline='') as stream:
        assert list(csv.DictReader(stream)) == spec['sample']
    expected = result['expected_codes']
    assert len(expected) == len(set(expected)) and adopted <= set(expected)
    measured = {}
    for pin in spec['w2_pins']:
        origin = json.loads(embedded(bundle, pin['result']))
        code = origin['code']
        assert code in adopted and code not in measured
        assert origin['status'] == 'COMPLETE_W2_AGGREGATE' and origin['n_sources'] == 192
        assert origin['sample_sha256'] == result['sample_sha256']
        assert not origin['threshold_fitting'] and not origin['method_selection']
        presence = list(csv.DictReader(io.StringIO(embedded(bundle, pin['presence']))))
        sheet = list(csv.DictReader(io.StringIO(embedded(bundle, pin['sheet']))))
        assert all(set(r) == set(PRESENCE_FIELDS) for r in presence)
        assert all(set(r) == set(SHEET_FIELDS) for r in sheet)
        validate_rows(presence, sheet, sample, code)
        measured[code] = (presence, sheet)
    assert set(measured) == set(result['codes_measured'])
    assert set(result['missing_codes']) == set(expected) - set(measured)
    output_presence, output_sheet = [], []
    for code in expected:
        if code in measured:
            presence, sheet = measured[code]
            # Copy every measured cell verbatim. No threshold, fusion or attribution calls.
            presence = [dict(r, export_status='verified_W2', missing_reason='') for r in presence]
            sheet = [dict(r, export_status='verified_W2', missing_reason='') for r in sheet]
        else:
            reason = 'adopted_pair_not_scored' if code in adopted else 'no_adopted_pair_at_freeze'
            presence, sheet = [], []
            for item, meta in sample.items():
                for arm in ARMS:
                    for ear in EARS:
                        row = dict.fromkeys(PRESENCE_FIELDS, 'NA')
                        row.update(item_id=item, source_id=meta['source_id'], version=arm,
                                   code=code, ear=ear, vocal_class=meta['vocal_class'],
                                   input_group=meta['input_group'], export_status='not_measured',
                                   missing_reason=reason)
                        presence.append(row)
                row = dict.fromkeys(SHEET_FIELDS, 'NA')
                row.update(item_id=item, source_id=meta['source_id'], code=code,
                           labelled_input_degradation=meta['degradation_types'],
                           wrapper_reason='No matched official-wrapper output',
                           export_status='not_measured', missing_reason=reason)
                sheet.append(row)
            validate_rows(presence, sheet, sample, code)
        output_presence.extend(presence)
        output_sheet.extend(sheet)
    assert len(output_presence) == 192 * 4 * 2 * len(expected)
    assert len(output_sheet) == 192 * len(expected)
    payloads = {
        Path('outputs/v25/w2_presence.csv'): csv_text(
            (*PRESENCE_FIELDS, 'export_status', 'missing_reason'), output_presence),
        Path('outputs/v25/w2_input_vs_output.csv'): csv_text(
            (*SHEET_FIELDS, 'export_status', 'missing_reason'), output_sheet),
    }
    for path, data in payloads.items():
        path.write_text(data, newline='')
    receipt = dict(
        utc=datetime.now(timezone.utc).isoformat(), kind='mentor_metadata_export',
        frozen=True, freeze_path=str(freeze_path), freeze_sha256=sha(freeze_path),
        w4_job=args.w4_job, w4_result_sha256=sha(result_path),
        package_sha256=sha(package_path), sample_sha256=sha(sample_path),
        source_hash=sha(__file__), expected_codes=expected,
        measured_codes=sorted(measured), missing_codes=sorted(set(expected)-set(measured)),
        original_sources=192, presence_rows=len(output_presence), sheet_rows=len(output_sheet),
        measured_cells_unchanged=True, missing_values='NA; never absent',
        metric_calculations=0, threshold_fitting=False, method_selection=False,
        outputs=[dict(path=str(p), sha256=sha(p), bytes=p.stat().st_size) for p in payloads],
    )
    Path('outputs/v25/provenance/mentor_tables_export.json').write_text(
        json.dumps(receipt, indent=2) + '\n')
    print(json.dumps({k: receipt[k] for k in ['presence_rows', 'sheet_rows', 'measured_codes', 'missing_codes']}))


if __name__ == '__main__':
    main()
