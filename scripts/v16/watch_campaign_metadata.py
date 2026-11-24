"""Bounded read-only watcher; return control on process exit, STOP or cutoff."""
from common import *
import argparse
import shutil


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--label', required=True)
    parser.add_argument('--pids', required=True, type=int, nargs='+')
    args = parser.parse_args()
    if not re.fullmatch(r'[a-z0-9-]+', args.label):
        raise ValueError('Portable unique label required')
    cutoff = dt.datetime(2026, 11, 9, 13, tzinfo=dt.timezone.utc)
    ctx = launch('metadata-watch-' + args.label, __file__, device='metadata-only',
        parameters=dict(pids=args.pids, interval_seconds=55, cutoff=cutoff.isoformat(),
                        new_metric_calls=0, new_gpu_hours=0, changes_processes=False))
    dest = OUT / ('metadata-watch-' + args.label)
    dest.mkdir()
    put(dest / 'intent.json', dict(utc=now(), parameters=ctx['parameters']))
    log = dest / 'observations.jsonl'
    reason = None
    with log.open('x') as stream:
        while reason is None:
            stamp = dt.datetime.now(dt.timezone.utc)
            processes = subprocess.run(['ps', '-p', ','.join(map(str, args.pids)),
                '-o', 'pid=,command='], capture_output=True, text=True)
            lines = [line.strip() for line in processes.stdout.splitlines() if line.strip()]
            expected = ('scripts/v16/resume_campaign_rolling.py',
                        'scripts/v16/resume_validation_final_availability.py',
                        'scripts/v16/b1_val_worker.py')
            alive = [int(line.split()[0]) for line in lines
                     if any(marker in line for marker in expected)]
            study = OUT / 'local-only/b1-official-validation/study'
            fixed = OUT / 'local-only/b1-official-fixed/campaign/samples'
            row = dict(utc=stamp.isoformat(), watched_alive=alive,
                fixed_completed=sum(1 for _ in fixed.glob('*.json')),
                final_candidate_indexes=sum(bool(re.fullmatch(r'final-[a-f0-9]{64}\.json', p.name))
                    for p in study.glob('final-*.json')),
                selection_exists=(OUT / 'b1-official-validation/selection.json').exists(),
                freeze_exists=Path('FROZEN_SELECTION_v16.json').exists(),
                stop_exists=Path('STOP').exists(), disk_free_bytes=shutil.disk_usage('.').free,
                evidence_scope='Filenames/process metadata only; no score values read or receipts verified')
            if row['stop_exists']:
                reason = 'ROOT_STOP'
            elif set(alive) != set(args.pids):
                reason = 'WATCHED_PROCESS_EXITED_OR_IDENTITY_CHANGED'
            elif row['selection_exists']:
                reason = 'SELECTION_ARTIFACT_APPEARED_REVIEW_REQUIRED'
            elif stamp >= cutoff:
                reason = 'FINAL_Z_CUTOFF'
            if reason:
                row['wake_reason'] = reason
            line = json.dumps(row, allow_nan=False)
            stream.write(line + '\n'); stream.flush()
            print(line, flush=True)
            if reason is None:
                time.sleep(min(55, max(0, (cutoff-stamp).total_seconds())))
    result = dict(utc=now(), status='OBSERVED', wake_reason=reason,
        last_observation=row, observations=artifact(log), new_metric_calls=0,
        new_gpu_hours=0, processes_changed=False)
    put(dest / 'result.json', result)
    record(ctx, 'v16_metadata_watch_' + args.label.replace('-', '_'),
        [dest/'intent.json', dest/'result.json', log], status='OBSERVED')


if __name__ == '__main__':
    main()
