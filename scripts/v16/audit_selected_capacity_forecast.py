"""Read the selected-test disk gate and its implications; never run a scorer."""
from common import *
import ast
import shutil


def main():
    ctx = launch('selected-capacity-forecast', __file__, device='metadata-only',
        parameters=dict(new_metric_calls=0, new_gpu_hours=0,
            reads_metric_values=False, execution_gates_changed=False))
    dest = OUT / 'selected-capacity-forecast'
    dest.mkdir()
    selected = Path('scripts/v16/b1_selected_execution.py')
    prior = OUT / 'disk-growth-observation/result.json'
    put(dest / 'intent.json', dict(utc=now(), sources=[artifact(selected),
        artifact('scripts/v16/retain_selected_validation.py'),
        artifact('scripts/v16/b1_earned_budget.py')],
        prior_projection=artifact(prior), parameters=ctx['parameters']))

    # Read constant syntax without importing a scorer, loading models or
    # accepting a new numerical implementation of the existing capacity gate.
    source = selected.read_text()
    if selected.read_bytes() != subprocess.check_output(['git', 'show', 'HEAD:' + str(selected)]):
        raise RuntimeError('Selected-test storage policy must already be committed')
    tree = ast.parse(source)
    constants = {node.targets[0].id: ast.unparse(node.value)
        for node in tree.body if isinstance(node, ast.Assign)
        and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)}
    capacity = next(node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == 'capacity')
    if constants.get('GIB') != '2 ** 30' or constants.get('LIMIT') != '36 * GIB':
        raise RuntimeError('Review changed selected-test allocation before forecasting')
    expected = 'used > LIMIT or free < 15 * GIB + LIMIT - used'
    if not any(isinstance(node, ast.If) and ast.unparse(node.test) == expected
               for node in ast.walk(capacity)):
        raise RuntimeError('Review changed selected-test capacity predicate')

    old = read(prior)
    if old['status'] != 'OBSERVED' or old['projection']['usable_for_execution_gate']:
        raise RuntimeError('Expected the retained descriptive disk projection')
    required = (36 + 15) * 2**30
    projected_free = old['projection']['projected_end_free_bytes']
    result = dict(utc=now(), status='RESOURCE_FORECAST_ONLY',
        selected_output_limit_bytes=36 * 2**30, retained_headroom_bytes=15 * 2**30,
        selected_initial_required_free_bytes=required,
        measured_free_bytes_now=shutil.disk_usage('.').free,
        prior_projection_utc=old['utc'],
        projected_free_after_fixed_bytes=projected_free,
        projected_shortfall_for_selected_bytes=max(0, required - projected_free),
        assumptions=old['projection'],
        selection_exists=(OUT / 'b1-official-validation/selection.json').exists(),
        freeze_exists=Path('FROZEN_SELECTION_v16.json').exists(),
        selected_campaign_exists=any((OUT / p).exists() for p in
            ('b1-selected-test', 'local-only/b1-selected-test')),
        conclusions=[
            'Current free space is not a reservation for a future selected test.',
            'The historical projection excludes later validation, retention and external writes.',
            'Actual capacity must pass after a complete validation choice and committed freeze.',
            'A resource refusal is not a method result and cannot justify another candidate.',
            'Retained validation audio has its own budget gate; this audit does not clear it.'],
        usable_for_execution_gate=False, processes_changed=False,
        new_metric_calls=0, new_gpu_hours=0, files_deleted=False,
        scientific_verdict=None)
    put(dest / 'result.json', result)
    record(ctx, 'v16_selected_capacity_forecast',
        [dest / 'intent.json', dest / 'result.json'], status=result['status'])
    print(json.dumps(result))


if __name__ == '__main__':
    main()
