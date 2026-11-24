"""Create/verify the official selection lock only from complete val evidence."""
from pathlib import Path
from common import OUT, artifact, now, read, stop
from b1_official_plan import committed_json, require_execution_plan
from b1_official_controller import atomic_document, committed_source, digest
from b1_val_protocol import ROOT, LOCAL
from b1_val_controller import prepare

FREEZE = Path('FROZEN_SELECTION_v16.json')
MODULES = ('b1_official_freeze', 'b1_selected_transfer', 'b1_selected_execution',
    'b1_selection_recovery_provenance',
    'b1_selection_finalization', 'b1_selection_transform', 'b1_transfer',
    'b1_streaming_scores', 'b1_streaming_render', 'b1_execution',
    'b1_frozen_test', 'lossless_float_archive', 'upstream_runtime',
    'pq_baseline_audit', 'b1_clap_runtime', 'b1_official_plan',
    'b1_authorized_protocol', 'b1_score_cache', 'b1_trial_journal',
    'b1_analysis_contract', 'lossless_dyadic_archive', 'target_guard',
    'b1_selected_evidence', 'b1_collected_evidence', 'common',
    'b1_selected_analysis', 'b1_selected_contract', 'b1_selected_aggregates',
    'b1_selected_statistics', 'b1_selected_rules', 'b1_selected_report',
    'b1_selected_group_cache', 'b1_selected_parallel', 'b1_statistics', 'baseline_analysis')


def payload():
    stop()
    binding, _ = prepare()
    if read(ROOT/'binding.json') != binding:
        raise RuntimeError('Original validation binding differs')
    summary, sp = committed_json(ROOT/'selection.json')
    retention, rp = committed_json(ROOT/'selected-retention/result.json')
    importance, ip = committed_json(ROOT/'importance.json')
    # Keep incomplete-selection refusal metadata-only. Numerical imports occur
    # after the completed evidence has been found; the scoring entry imports
    # Torch first, preserving the canonical runtime's library loading order.
    from b1_selection_finalization import validate_final, selected_branch
    from b1_selection_transform import SelectionConfig
    chosen = validate_final(summary, summary['counts'], binding['rows'])
    if chosen is None:
        raise RuntimeError('No nontrivial validation winner; no method freeze is allowed')
    from b1_selection_recovery_provenance import recovery_provenance
    recovery = recovery_provenance(summary, sp, ip)
    if (retention['status'] != 'RETAINED_PENDING_COMMITTED_FREEZE' or
            retention['chosen'] != chosen or retention['selection'] != sp or
            retention['importance'] != ip or importance['counts'] != summary['counts'] or
            retention['counts'] != summary['counts'] or retention['new_metrics'] != 0 or
            retention['new_trials'] != 0 or len(retention['retained']) != len(binding['rows']) or
            retention['rows'] != binding['rows'] or
            retention['source_binding'] != artifact(ROOT/'binding.json') or
            retention['runtime'] != artifact(ROOT/'runtime.json') or
            retention['selected_test_scored'] or retention['frozen_selection_created']):
        raise RuntimeError('Complete retained validation outcome and importance required')
    expected = {r['sample_id']: r for r in binding['rows']}
    config = SelectionConfig(**chosen['config'])
    if len({r['sample_id'] for r in retention['retained']}) != len(expected):
        raise RuntimeError('Duplicate retained sample')
    for row in retention['retained']:
        if row['sample_id'] not in expected or row['source_id'] != expected[row['sample_id']]['source_id']:
            raise RuntimeError('Retained validation identity differs')
        pin = row['receipt']
        if artifact(pin['path']) != pin:
            raise RuntimeError('Retained validation receipt changed')
        saved = read(pin['path'])
        for key in ('original_render','audio','floats'):
            if artifact(saved[key]['path']) != saved[key]:
                raise RuntimeError('Retained selected audio changed')
        fp = read(saved['floats']['path'])
        if artifact(fp['archive']['path']) != fp['archive']:
            raise RuntimeError('Retained float archive changed')
        branch = selected_branch(config, chosen['routes'], expected[row['sample_id']]['attributes'])
        if row['branch'] != branch:
            raise RuntimeError('Retained validation route differs from selected route')
        spec = read(saved['original_render']['path'])['specification']
        if (spec['branch'] != branch or spec['inputs'] !=
                {b: binding['input_pins'][row['sample_id']][b] for b in ('X','V','S')}):
            raise RuntimeError('Retained validation render differs from selected inputs/branch')
        if branch != 'S' and spec['config'] != dict(chosen['config'], transfer=branch):
            raise RuntimeError('Retained validation render differs from selected configuration')
    test = require_execution_plan('fixed_test')
    if set(chosen['selection_sources']) & {r['source_id'] for r in test['rows']}:
        raise RuntimeError('Selection/test source overlap')
    if retention['test_plan_identity'] != test['identity_sha256']:
        raise RuntimeError('Retained selection and frozen test plan differ')
    runtime, runtime_pin = committed_json(ROOT/'runtime.json')
    canonical, cp = committed_json(OUT/'canonical-runtime-audit-v2/runtime.json')
    return dict(schema=1, scope='official_val_selection_then_official_test',
        status='FROZEN_SELECTION', **chosen, validation_counts=summary['counts'],
        selection_result=sp, retention_result=rp, importance_result=ip,
        validation_runtime=runtime_pin, canonical_runtime=cp,
        validation_binding=artifact(ROOT/'binding.json'),
        validation_recovery=recovery,
        test_plan_identity=test['identity_sha256'], test_manifest_sha256=digest(test['rows']),
        test_samples=1400, test_sources=200, support_frames=test['support_frames'],
        implementations=[committed_source('scripts/v16/'+n+'.py') for n in MODULES],
        selected_test_passes=1, test_dependent_selection=False,
        normalization_scope='frozen_official_val', original_failed_checks_retained=True)


def create():
    value = payload()  # Fail before creating any lock if selection is incomplete.
    if FREEZE.exists():
        previous = read(FREEZE)
        if {k:v for k,v in previous.items() if k!='utc'} != value:
            raise RuntimeError('An existing freeze cannot be replaced')
        return previous
    value['utc'] = now()
    atomic_document(FREEZE, value)
    return value


class OfficialFreeze:
    def __init__(self):
        stop()
        self.value, self.pin = committed_json(FREEZE)
        if {k:v for k,v in self.value.items() if k!='utc'} != payload():
            raise RuntimeError('Committed freeze differs from complete selection evidence')
        self.plan = require_execution_plan('fixed_test')
        self.rows = self.plan['rows']
        self.pins = [self.pin, *self.value['implementations'], *self.plan['manifests'],
            *[self.value[k] for k in ('selection_result','retention_result','importance_result',
                'validation_runtime','canonical_runtime','validation_binding')]]
        if self.value['validation_recovery'] is not None:
            self.pins += self.value['validation_recovery']['pins']
        self.commit = __import__('subprocess').check_output(
            ['git','log','-1','--format=%H','--',str(FREEZE)],text=True).strip()
        self.verify()

    def verify(self):
        stop()
        from b1_authorized_protocol import require_execution_gates
        require_execution_gates()
        if any(artifact(p['path']) != p for p in self.pins):
            raise RuntimeError('Frozen selection or source evidence changed')
        if committed_json(FREEZE)[1] != self.pin:
            raise RuntimeError('Freeze must stay committed before every test operation')


if __name__ == '__main__':
    import json
    print(json.dumps(create(), allow_nan=False))
