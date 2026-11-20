"""Serialize released metadata only; estimators execute solely on Kaggle."""
import ast
import base64
import gzip
import hashlib
import json
from pathlib import Path
from guard_c3 import ROOT, guard, validate_release_document, validate_science_pin
from prepare_initial import make


def main():
    guard()
    release_bytes = (ROOT/'outputs/lanes/c3/provenance/test60_release.json').read_bytes()
    release = validate_release_document(json.loads(release_bytes))
    auth_bytes = (ROOT/'outputs/lanes/c3/provenance/test60_access.json').read_bytes()
    auth = json.loads(auth_bytes)
    assert auth['release_sha256'] == hashlib.sha256(release_bytes).hexdigest()
    context = dict(science_scope='released_test60_independent_verification',
                   test60_authorization_sha256=hashlib.sha256(auth_bytes).hexdigest())
    auth['authorization_sha256'] = context['test60_authorization_sha256']
    pins = {}

    def read(ref):
        raw = (ROOT/ref).read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        validate_science_pin(dict(ref=ref, sha256=sha), context, auth)
        assert auth['allowed_inputs'][ref] == sha
        pins[ref] = sha
        return json.loads(raw)

    expected = read(release['aggregate_path'])
    base = Path(release['aggregate_path']).parent
    manifest = read(str(base.parents[1]/'manifest.json'))
    cohort = read('outputs/v29/cohorts/test60.json')
    selection = read('outputs/v29/provenance/train_selection_residual_v29b.json')
    calibration = {r['separator']:r['calibration_f_s'] for r in selection['candidates']
                   if r['separator'] in selection['selected_models']}
    draw_receipt = read(str(base/'draws.json'))
    leakage = read(str(base/'leakage.json'))
    region_missing = read(str(base/'missing.json'))
    tables = []
    for part in expected['table_partitions']:
        ref = str(base/part['path'])
        rows = read(ref)
        assert pins[ref] == part['sha256'] and len(rows) == part['rows']
        assert len(tables) == part['start']
        tables.extend(rows)
    kind_rows = {}
    for kind in ['core', 'supplement']:
        rows = []
        ids = []
        for pin in manifest['inputs']:
            ref = pin['ref']
            if '/v29-test-'+kind+'-' not in ref or not ref.endswith('/result.json'):
                continue
            result = read(ref)
            assert pins[ref] == pin['sha256']
            for key in ['cohort_sha256', 'selection_sha256', 'evaluator_binding']:
                assert result[key] == expected[key]
            assert result['test_outside_subset_accessed'] is False
            if kind == 'core':
                assert result['residual_mode'] is True
            rows.extend(result['rows'])
            ids.extend(result['source_ids'])
        assert len(ids) == len(set(ids)) == 60 and set(ids) == set(cohort['source_ids'])
        kind_rows[kind] = rows
    source = 'src/lanes/c3/verify_test60_secondary.py'
    script = 'scripts/lanes/c3/prepare_test60_secondary.py'
    contract = 'docs/lanes/c3/TEST60_SECONDARY_CONTRACT.md'
    for ref in [contract, 'docs/v29/PREREG_LOCALISATION.md', 'docs/v29/LOCALISATION_IMPLEMENTATION.md']:
        pins[ref] = hashlib.sha256((ROOT/ref).read_bytes()).hexdigest()
    accounts = guard()['leases']['C3']
    assert set(accounts) == {'vanthinhh', 'tietietie', 'cementtttt', 'tnpham1710'}
    packages = []
    for kind in ['core', 'supplement']:
        for number, separator in enumerate(['htdemucs', 'scnet_small', 'melband_kj', 'mixture']):
            rows = []
            for r in kind_rows[kind]:
                if r['separator'] != separator:
                    continue
                keys = ['source_id', 'group', 'vocal_class', 'separator', 'stem', 'aligned', 'region', 'contrast']
                keys += (['distance','floor','cross_separator_c','calibration_f_s','quality','self_quality',
                          'loss','si_sdr','candidate_rms','reference_rms'] if kind == 'core'
                         else ['pq_candidate','pq_reference','delta_pq','vocal_features'])
                rows.append({k:r[k] for k in keys if k in r})
            payload = dict(kind=kind, separator=separator,
                cohort=[{k:r[k] for k in ['source_id','group','vocal_class']} for r in cohort['rows']],
                rows=rows, calibration=calibration, draw_receipt=draw_receipt, region_missing=region_missing,
                tables=[t for t in tables if t['kind'] == kind and t['separator'] == separator],
                leakage_rows=[r for r in leakage['rows'] if r['separator'] == separator] if kind == 'core' else [],
                leakage_tables=[r for r in leakage['tables'] if r['separator'] == separator] if kind == 'core' else [])
            packed = gzip.compress(json.dumps(payload, separators=(',', ':'), allow_nan=False).encode(), mtime=0)
            code = (ROOT/source).read_text()+'\nimport base64,gzip\n'
            code += 'payload_bytes=gzip.decompress(base64.b85decode('+repr(base64.b85encode(packed).decode())+'))\n'
            code += 'assert hashlib.sha256(payload_bytes).hexdigest()=='+repr(hashlib.sha256(gzip.decompress(packed)).hexdigest())+'\n'
            code += 'run_secondary(json.loads(payload_bytes))\n'
            ast.parse(code)
            name = 'c3-test60-secondary-'+kind+'-'+separator.replace('_','-')+'-r1'
            make(name, accounts[number], code, 'c3-test60-secondary', inputs=sorted(pins),
                 source_files=[source,script], priority=5)
            folder = ROOT/'outputs/lanes/c3/jobs'/name
            m = json.loads((folder/'manifest.json').read_text())
            assert m['status'] == 'PREPARED'
            m.update(context, task='Released test60 secondary verification only; no tuning')
            (folder/'manifest.json').write_text(json.dumps(m, indent=2)+'\n')
            (folder/'payload.json.gz').write_bytes(packed)
            packages.append(dict(job=name, kind=kind, separator=separator, table_rows=len(payload['tables']),
                                 source_rows=len(rows), script_bytes=len(code.encode()),
                                 payload_sha256=hashlib.sha256(packed).hexdigest()))
    (ROOT/'outputs/lanes/c3/provenance/test60_secondary_preparation.json').write_text(json.dumps(dict(
        packages=packages, source_sha256=hashlib.sha256((ROOT/source).read_bytes()).hexdigest(),
        c1_aggregate_implementation_read=False, science_executed_locally=False, **context), indent=2)+'\n')


if __name__ == '__main__':
    main()
