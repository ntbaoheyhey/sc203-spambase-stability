"""Read-only validation audit; no scorer imports or official-test reads."""
import collections
import datetime as dt
import fcntl
import hashlib
import json
from pathlib import Path
import re
import subprocess

OUT = Path('outputs/v16_20261108T162135Z')
LOCAL = OUT / 'local-only/b1-official-validation'
STUDY = LOCAL / 'study'
DEST = OUT / 'v18'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def read(path):
    return json.loads(Path(path).read_text())


def pin(path):
    return dict(path=str(path), sha256=digest(Path(path).read_bytes()))


def utc(timestamp):
    return dt.datetime.fromtimestamp(timestamp, dt.timezone.utc).isoformat()


def main():
    journal = STUDY / 'journal/events.jsonl'
    events = [json.loads(line) for line in journal.read_text().splitlines()]
    previous = None
    slots = {}
    seen = set()
    transitions = collections.defaultdict(list)
    for revision, event in enumerate(events):
        core = {k: v for k, v in event.items() if k != 'event_hash'}
        assert event['revision'] == revision
        assert event['previous_event_hash'] == previous
        assert event['event_hash'] == digest(canonical(core))
        assert event['event_hash'] not in seen
        seen.add(event['event_hash'])
        previous = event['event_hash']
        snapshot = journal.parent / event['snapshot']
        assert snapshot.parent == journal.parent
        assert digest(snapshot.read_bytes()) == event['snapshot_sha256']
        if 'slot_id' in event['details']:
            slot = event['details']
            slots[slot['slot_id']] = slot
            transitions[slot['slot_id']].append(event['kind'])
    assert sorted(slots) == list(range(150))
    for slot_id, slot in slots.items():
        expected = ['SLOT_RESERVED', 'TRIAL_INTENT']
        expected += (['RESULT_STORED', 'TRIAL_COMPLETED'] if slot['status'] == 'COMPLETE'
                     else ['TRIAL_FAILED_COUNTED'])
        assert transitions[slot_id] == expected
        assert digest(canonical(slot['config'])) == slot['config_sha256']

    def artifact(index_pin):
        assert index_pin['name'] == index_pin['sha256'] + '.json'
        path = STUDY / 'artifacts' / index_pin['name']
        assert digest(path.read_bytes()) == index_pin['sha256']
        return read(path)

    def index(path):
        value = read(path)
        assert value['specification_hash'] == events[-1]['spec']['specification_hash']
        return artifact(value['artifact'])

    for slot in slots.values():
        if slot['status'] == 'COMPLETE':
            value = artifact(slot['result']['evidence']['evaluation'])
            assert value['slot_id'] == slot['slot_id'] and value['config'] == slot['config']
            artifact(value['bundle_evidence'])
    configs = {s['config_sha256']: s['config'] for s in slots.values()}
    union = index(STUDY / 'final-candidate-union.json')
    assert union['configurations'] == configs
    assert union['trial_slots_sha256'] == digest(canonical(list(slots.values())))
    for fold in range(5):
        index(STUDY / f'outer-{fold}-intent.json')
        index(STUDY / f'outer-{fold}-result.json')
    final = []
    for path in STUDY.glob('final-*.json'):
        if not re.fullmatch(r'final-[a-f0-9]{64}\.json', path.name):
            continue
        value = index(path)
        config_hash = path.name[6:-5]
        assert value['config_sha256'] == config_hash
        assert value['config'] == configs[config_hash]
        if value['status'] == 'EVALUATED':
            artifact(value['bundle_evidence'])
        final.append(dict(index=pin(path), config_sha256=config_hash,
                          status=value['status'], mtime_utc=utc(path.stat().st_mtime),
                          birthtime_utc=utc(path.stat().st_birthtime)))
    final.sort(key=lambda r: r['mtime_utc'])
    assert sorted(r['config_sha256'] for r in final) == sorted(configs)[:len(final)]
    for ordinal, value in enumerate(final, 1):
        value['ordinal'] = ordinal

    recovery = read(OUT / 'validation-final-availability-continuation/intent.json')
    assert pin(journal) == recovery['snapshot']['journal']
    missing = []
    metrics = LOCAL / 'execution/metrics'
    for path in sorted(metrics.glob('*/intent.json')):
        if (path.parent / 'result.json').exists():
            continue
        value = read(path)
        assert digest(canonical(value['request'])) == path.parent.name
        render_path = Path(value['render']['path'])
        assert pin(render_path) == value['render']
        render = read(render_path)
        matches = [s for s in slots.values()
                   if dict(s['config'], transfer=render['specification']['branch'])
                   == render['specification']['config']]
        binding = read(OUT / 'b1-official-validation/binding.json')
        ids = [sid for sid, pins in binding['input_pins'].items()
               if {b: pins[b] for b in ('X', 'V', 'S')} == render['specification']['inputs']
               and pins['C'] == value['request']['clean']]
        assert len(ids) == 1
        missing.append(dict(intent=pin(path), utc=value['utc'], render=value['render'],
                            sample_id=ids[0], branch=render['specification']['branch'],
                            resolved_config=render['specification']['config'],
                            matching_slots=[{k: s[k] for k in ('slot_id', 'fold', 'trial_number',
                                'status', 'config', 'config_sha256')} for s in matches],
                            complete_marker=(path.parent / 'complete.json').exists(),
                            known_before_recovery=pin(path) in recovery['snapshot']['diagnosed_intents']))
    locks = []
    for path in [OUT / 'b1-official-validation/.controller.lock', STUDY / 'journal/.lock',
                 LOCAL / 'budget.lock', OUT / 'local-only/watch/singleton.lock',
                 OUT / 'b1-official-fixed/.controller.lock']:
        with path.open('r+') as stream:
            try:
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
                held = False
                fcntl.flock(stream, fcntl.LOCK_UN)
            except BlockingIOError:
                held = True
        locks.append(dict(path=str(path), held=held, owner=None if not held else 'UNRESOLVED'))
    process_text = subprocess.check_output(['ps', '-axo', 'pid,ppid,etime,comm,args'], text=True)
    processes = []
    for line in process_text.splitlines():
        parts = line.split(None, 4)
        if len(parts) == 5 and ('python' in Path(parts[3]).name.lower() or Path(parts[3]).name == 'caffeinate'):
            if any(s in parts[4] for s in ('v16_watch.py', 'scripts/v16/resume_', 'b1_val_worker.py',
                                          'b1_official_analysis.py')):
                processes.append(dict(pid=int(parts[0]), ppid=int(parts[1]), elapsed=parts[2]))
    attempts = []
    for path in sorted((OUT / 'b1-official-validation/attempts').glob('*/result.json')):
        value = read(path)
        attempts.append(dict(receipt=pin(path), utc=value['utc'], status=value['status'],
                             error=value.get('error'), final_indexes_by_mtime=sum(
                                 r['mtime_utc'] <= value['utc'] for r in final)))
    result = dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
        status='INTEGRITY_PASS_WITH_ADDITIONAL_UNRESOLVED_METRIC',
        head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        journal=pin(journal), journal_events=len(events),
        last_journal_event={k: events[-1][k] for k in ('revision', 'utc', 'kind', 'event_hash')},
        hash_chain_valid=True, every_snapshot_hash_valid=True, duplicate_or_missing_journal_events=False,
        original_recovery_journal_unchanged=True,
        slot_states=dict(collections.Counter(s['status'] for s in slots.values())),
        slots_per_fold=dict(collections.Counter(s['fold'] for s in slots.values())),
        unique_sampled_configurations=len(configs), final_indexes=len(final),
        final_states=dict(collections.Counter(r['status'] for r in final)),
        final_index_timeline=final, all_index_and_referenced_artifact_hashes_valid=True,
        final_indexes_form_sorted_union_prefix=True, outer_results=5,
        metric_intents=len(list(metrics.glob('*/intent.json'))),
        metric_results=len(list(metrics.glob('*/result.json'))), unresolved_requests=missing,
        attempts=attempts, locks=locks, matching_live_processes=processes,
        original_recovery_intent=pin(OUT / 'validation-final-availability-continuation/intent.json'),
        no_test_files_opened=True, new_metric_calls=0, new_trials=0, new_gpu_hours=0)
    DEST.mkdir(parents=True, exist_ok=True)
    target = DEST / 'state-check.json'
    with target.open('x') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write('\n')
    print(json.dumps({k: v for k, v in result.items() if k not in
                     ('final_index_timeline', 'attempts')}, indent=2))


if __name__ == '__main__':
    main()
