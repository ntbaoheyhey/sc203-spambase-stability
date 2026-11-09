"""Read operational progress without importing a scorer or reading metric values."""
from common import *
import argparse
from collections import Counter
import shutil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--label', required=True)
    args = parser.parse_args()
    if not re.fullmatch(r'[a-z0-9-]+', args.label):
        raise ValueError('Portable unique observation label required')
    ctx = launch('campaign-observation-' + args.label, __file__,
        device='metadata-only', parameters=dict(new_metric_calls=0, new_gpu_hours=0,
            process_changes=False, reads_metric_values=False))
    dest = OUT / ('campaign-observation-' + args.label)
    dest.mkdir()
    put(dest / 'intent.json', dict(utc=now(), parameters=ctx['parameters']))
    stamp = dt.datetime.now(dt.timezone.utc)
    fixed_root = OUT / 'local-only/b1-official-fixed/campaign/samples'
    files = sorted(fixed_root.glob('*.json'))
    times = [p.stat().st_mtime for p in files]
    journal = OUT / 'local-only/b1-official-validation/study/journal/events.jsonl'
    raw = journal.read_bytes()
    # An append may be in flight. Bind exactly the complete-line prefix read;
    # never acquire the active study lock or repair/truncate its journal.
    end = raw.rfind(b'\n') + 1
    prefix = raw[:end]
    events = [json.loads(line) for line in prefix.splitlines() if line.strip()]
    slots = {e['details']['slot_id']: e['details'] for e in events
             if 'slot_id' in e['details']}
    windows = []
    for minutes in (15, 30, 60):
        count = sum(stamp.timestamp() - minutes * 60 <= t <= stamp.timestamp() for t in times)
        rate = count * 60 / minutes
        windows.append(dict(minutes=minutes, completed=count, samples_per_hour=rate,
            projected_remaining_scoring_hours=(1400 - len(files)) / rate if rate else None))
    processes = subprocess.check_output(['ps', '-Ao', 'pid,ppid,etime,%cpu,%mem,command'], text=True)
    relevant = [redact(line) for line in processes.splitlines() if
        any(marker in line for marker in ('scripts/v16/resume_campaign_rolling.py', 'scripts/v16/run_b1_earned_budget.py fixed',
            'scripts/v16/resume_validation_after_rename.py', 'scripts/v16/b1_val_worker.py',
            'scripts/v16/b1_official_analysis.py', 'scripts/v16/b1_selected_execution.py'))]
    result = dict(utc=stamp.isoformat(), status='OBSERVED', fixed_completed=len(files),
        fixed_expected=1400, fixed_receipt_stems=[p.stem for p in files], windows=windows,
        validation_allocated=len(slots), validation_states=dict(Counter(s['status'] for s in slots.values())),
        validation_per_fold=[sum(s['fold'] == f for s in slots.values()) for f in range(5)],
        journal=dict(path=str(journal), complete_prefix_bytes=len(prefix),
            complete_prefix_sha256=hashlib.sha256(prefix).hexdigest(),
            trailing_partial_bytes=len(raw)-len(prefix), last_event_utc=events[-1]['utc']),
        processes=relevant, stop_exists=Path('STOP').exists(),
        selection_exists=(OUT / 'b1-official-validation/selection.json').exists(),
        freeze_exists=Path('FROZEN_SELECTION_v16.json').exists(),
        disk_free_bytes=shutil.disk_usage('.').free,
        scoring_forecast_excludes='Statistics, verification, visual review, selected test and interruptions.',
        snapshot_is_atomic_across_workers=False, scientific_verdict=None,
        new_metric_calls=0, new_gpu_hours=0)
    put(dest / 'result.json', result)
    record(ctx, 'v16_campaign_observation_' + args.label.replace('-', '_'),
           [dest / 'intent.json', dest / 'result.json'], status='OBSERVED')
    print(json.dumps({k: v for k, v in result.items() if k not in ('fixed_receipt_stems', 'processes')}))


if __name__ == '__main__':
    main()
