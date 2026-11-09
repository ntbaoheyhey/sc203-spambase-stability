"""Diagnose final-union availability from receipts; never import a scorer."""
from common import *


def canonical_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
        ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def main():
    ctx = launch('validation-final-availability-audit', __file__, device='metadata-only',
        parameters=dict(new_metric_calls=0, new_trials=0, new_gpu_hours=0,
            reads_metric_values=False, changes_active_sources=False))
    dest = OUT/'validation-final-availability-audit'
    dest.mkdir()
    local = OUT/'local-only/b1-official-validation'
    history_path = OUT/'validation-second-budget-recovery-v2/result.json'
    history = read(history_path)
    binding_path = OUT/'b1-official-validation/binding.json'
    runtime_path = OUT/'b1-official-validation/runtime.json'
    binding, runtime = read(binding_path), read(runtime_path)['runtime']
    journal = local/'study/journal/events.jsonl'
    raw = journal.read_bytes()
    prefix = raw[:raw.rfind(b'\n')+1]
    events = [json.loads(line) for line in prefix.splitlines() if line]
    slots = {e['details']['slot_id']:e['details'] for e in events
             if 'slot_id' in e['details']}
    failed = [s for s in slots.values() if s['status']=='FAIL']
    sources = [artifact('scripts/v16/'+name+'.py') for name in
        ('b1_val_runner','b1_val_memory','b1_val_provider','b1_val_remote','b1_val_controller')]
    put(dest/'intent.json', dict(utc=now(), parameters=ctx['parameters'], sources=sources,
        history=artifact(history_path), binding=artifact(binding_path), runtime=artifact(runtime_path),
        journal_complete_prefix_sha256=hashlib.sha256(prefix).hexdigest(),
        journal_complete_prefix_bytes=len(prefix), allocated_at_read=len(slots)))
    diagnoses = []
    for pin in history['preserved_lost_intents']:
        if artifact(pin['path']) != pin:
            raise RuntimeError('Historical ambiguous intent changed')
        path = Path(pin['path'])
        if (path.parent/'result.json').exists() or (path.parent/'complete.json').exists():
            raise RuntimeError('Historical ambiguity state changed; re-diagnose')
        intent = read(path)
        if artifact(intent['render']['path']) != intent['render']:
            raise RuntimeError('Historical render identity changed')
        rendered = read(intent['render']['path'])
        spec = rendered['specification']
        rows = [r for r in binding['rows'] if
            {b:binding['input_pins'][r['sample_id']][b] for b in ('X','V','S')} == spec['inputs']]
        if len(rows) != 1 or spec['branch'] not in ('B1-0','B1-C'):
            raise RuntimeError('Ambiguous request must match one original validation sample')
        row = rows[0]
        request = dict(audio=rendered['pcm_sha256'],
            clean=binding['input_pins'][row['sample_id']]['C'],
            attributes=row['attributes'], runtime=canonical_hash(runtime))
        if request != intent['request'] or path.parent.name != canonical_hash(request):
            raise RuntimeError('Request does not match original validation identity')
        matching = [s for s in failed if dict(s['config'], transfer=spec['branch']) == spec['config']]
        if len(matching) != 1 or spec['runtime'] != canonical_hash(runtime):
            raise RuntimeError('Request must match one retained failed trial and runtime')
        slot = matching[0]
        diagnoses.append(dict(slot_id=slot['slot_id'], fold=slot['fold'],
            config=slot['config'], sample_id=row['sample_id'],
            branch=spec['branch'], intent=pin, render=intent['render'],
            specification=spec, request=request,
            original_failure_reason=slot['failure_reason'],
            final_union_status='UNAVAILABLE_WITHOUT_REPEATING_AMBIGUOUS_CALL'))
    if {d['slot_id'] for d in diagnoses} != {0,4}:
        raise RuntimeError('Only the two diagnosed original failures are in scope')
    if any(artifact(p['path']) != p for p in sources):
        raise RuntimeError('Active implementation changed during read-only audit')
    result = dict(utc=now(), status='VERIFIED_FUTURE_FINALIZATION_BLOCKER',
        diagnoses=diagnoses, allocated_at_read=len(slots),
        current_campaign_failed=False, active_processes_changed=False,
        mechanism=['Final comparison retains all sampled configurations, including failed slots.',
            'Provider requests both B1 branches for every original validation sample.',
            'Memory scorer refuses an existing intent without result before repeating a metric.',
            'Remote provider raises RuntimeError; final comparison handles only TrialUnavailable.'],
        next_action='Prepare a receipt-bound final-stage availability adapter; do not edit live sources or retry ambiguous calls.',
        new_metric_calls=0, new_trials=0, new_gpu_hours=0, scores_read=False)
    put(dest/'result.json', result)
    record(ctx, 'v16_validation_final_availability_audit',
        [dest/'intent.json',dest/'result.json'], status=result['status'])
    print(json.dumps({k:v for k,v in result.items() if k not in ('diagnoses','mechanism')}))


if __name__=='__main__':
    main()
