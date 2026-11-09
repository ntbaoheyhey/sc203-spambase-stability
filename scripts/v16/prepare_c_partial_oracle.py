"""Lock the bounded, score-independent validation-only partial-EQ oracle cohort."""
from common import *


def main():
    ctx = launch('c-partial-oracle-prepare', __file__, device='metadata-audit',
                 parameters=dict(new_metrics=0, new_trials=0, new_gpu_hours=0))
    from b1_authorized_protocol import require_execution_gates
    gates = require_execution_gates()
    dest = OUT / 'c-partial-oracle-plan'; dest.mkdir()
    records_path = OUT / 'operator-provenance-val/records.json'
    records = read(records_path)
    binding_path = OUT / 'b1-official-validation/binding.json'
    binding = read(binding_path)
    engine_path = OUT / 'local-only/b1-official-validation/execution/binding.json'
    engine = read(engine_path)
    rows = {r['sample_id']: r for r in binding['rows']}
    selected = []; excluded = []
    for record_row in records:
        sid = record_row['sample_id']; row = rows[sid]
        assert row['official_split'] == 'val' and row['source_id'] == record_row['source_id']
        assert row['attributes'] == record_row['specifics']
        if record_row['status'] != 'OPERATOR_CHECKED':
            excluded.append(dict(sample_id=sid, reason=record_row['reason'])); continue
        assert len(row['attributes']) == 1 and len(record_row['synthetic_controls']) == 2
        assert all(c['inverse_identity_pass'] for c in record_row['synthetic_controls'])
        assert artifact(record_row['metadata']['path']) == record_row['metadata']
        selected.append(dict(row=row, paths=engine['paths'][sid], pins=engine['input_pins'][sid],
            inverse_sections=record_row['inverse_sections'], metadata=record_row['metadata'],
            hidden_clipping=record_row['hidden_clipping'],
            missing_normalization_branch=record_row['forward_check']['upstream_would_randomly_normalize']))
    assert len(selected) == 21 and len(excluded) == 43
    assert len({r['row']['source_id'] for r in selected}) == 21
    plan = dict(utc=now(), scope='official_val_partial_oracle', selection='all_preexisting_stable_operators',
        rows=selected, exclusions=excluded, support_frames=1320960,
        branches=['X', 'S', 'O'], parameters_fitted=0, test_audio_read=False,
        protocol=artifact(DOCS / 'C_PARTIAL_ORACLE_PROTOCOL.md'), operator_records=artifact(records_path),
        original_validation_binding=artifact(binding_path), engine_binding=artifact(engine_path),
        gates=gates, runtime=engine['runtime'], model=engine['model'],
        budget_bytes=2**30, additional_margin_bytes=2**21, threads=2,
        bootstrap_seed=20261109, bootstrap_replicates=10000, new_gpu_hours=0)
    put(dest / 'plan.json', plan)
    put(dest / 'result.json', dict(utc=now(), status='PLAN_READY_FOR_COMMIT', selected=21,
        excluded=43, original_controls_passed=42, new_metrics=0, new_trials=0, new_gpu_hours=0))
    record(ctx, 'v16_c_partial_oracle_prepare', [dest / 'plan.json', dest / 'result.json'], status='PASS', split='official_val')
    print(json.dumps(read(dest / 'result.json')))


if __name__ == '__main__': main()
