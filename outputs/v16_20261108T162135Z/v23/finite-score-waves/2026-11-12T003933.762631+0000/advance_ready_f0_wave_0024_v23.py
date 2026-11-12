"""One finite, serialized continuation of existing F0 work; no remote retries."""
import datetime as dt
import json
import os
from pathlib import Path
import subprocess
import sys
import time

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, utc

base = Path('outputs/v16_20261108T162135Z')
jobs = base / 'v20b'
allowed = ('vientaifjs', 'cementtttt', 'aajayagh', 'mnhcutephoomaique',
           'sirvesta128', 'tnpham1710', 'tietietie', 'lquangnhtt')
terminal = {'COMPLETE', 'ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED', 'REJECTED_NO_JOB'}
read = lambda path: json.loads(Path(path).read_text())
docs = reenter()
dest = base / 'v23/finite-score-waves' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
env = dict(os.environ, KAGGLE_CONFIG_DIR=str(Path.home() / '.config/sc203'))
remote = '.qa/v15-remote/bin/python'
wrapper = '.qa/v21/scripts/run_sc203_locked_v23.py'
progress('PRE-STEP v23/finite original F0 scoring wave: authority=section 2/W.6/5b; duplicate check=original registry, submission intent, complete summary receipts and immutable source ownership; accounts=eight approved SC203 profiles/CPU/GPU=0. Sequential local operations dispatch independent remote partitions; no scientific retry or aggregate analysis.')
events = []
last_poll = time.monotonic()


def run(label, args):
    assert not Path('STOP').exists()
    path = dest / (str(len(events)).zfill(3) + '-' + label + '.log')
    with path.open('x') as stream:
        result = subprocess.run(args, env=env, stdout=stream, stderr=subprocess.STDOUT)
    raw = path.read_text()
    sanitized = path.with_suffix('.redacted.log')
    sanitized.write_text(raw.replace(str(Path.home()), '<HOME>'))
    item = dict(utc=utc(), stage=label, returncode=result.returncode,
                log=str(sanitized))
    events.append(item)
    with (dest / 'events.jsonl').open('a') as stream:
        stream.write(json.dumps(item) + '\n')
    print(json.dumps(item), flush=True)
    return result.returncode


def refresh_if_due():
    global last_poll
    if time.monotonic() - last_poll >= 240:
        run('observe-originals', ['python3', '.qa/v21/scripts/poll_final_f0_wave_v23.py'])
        last_poll = time.monotonic()


def registered():
    return read(jobs / 'kaggle-runs.json')['runs']


def capacity(account):
    active = []
    now = dt.datetime.now(dt.timezone.utc)
    for item in registered():
        folder = Path(item['folder'])
        if item['account'] != account or item.get('gpu') or not (folder / 'submission.json').exists():
            continue
        if (folder / 'rejected-no-job.json').exists():
            continue
        status_path = folder / 'latest-status.json'
        if not status_path.exists():
            return None
        status = read(status_path)
        if status['status'] not in terminal:
            if (now - dt.datetime.fromisoformat(status['utc'])).total_seconds() >= 540:
                return None
            active.append(folder.name)
    return 5 - len(active)


# Collect only original terminal summaries. A complete summary is never fetched twice.
for account in allowed:
    for item in registered():
        folder = Path(item['folder'])
        if item['account'] != account or not folder.name.endswith('v23'):
            continue
        kind = 'score' if '-f0-score-' in folder.name else 'render' if '-f0-render-' in folder.name else None
        if not kind or not (folder / 'submission.json').exists() or (folder / 'summary-collection.json').exists():
            continue
        status_path = folder / 'latest-status.json'
        if not status_path.exists() or read(status_path)['status'] not in {'COMPLETE', 'ERROR', 'CANCELLED'}:
            continue
        refresh_if_due()
        run('collect-' + folder.name, [remote, wrapper, '.qa/v21/scripts/collect_f0_reports_v23.py', str(folder), '--kind', kind])

# Every render in this snapshot is the original registered owner, including
# already-recorded capacity routing. Superseded preparations are never considered.
for account in allowed:
    renders = [Path(r['folder']) for r in registered()
               if r['account'] == account and '-f0-render-' in Path(r['folder']).name
               and Path(r['folder']).name.endswith('v23')]
    for folder in renders:
        summary = folder / 'summary-collection.json'
        if not summary.exists() or read(summary)['status'] != 'COMPLETE':
            continue
        inputs = read(folder / 'inputs.json')
        if inputs['partition_index'] == 1:
            continue
        score = jobs / (inputs['arm'].lower() + '-f0-score-' + format(inputs['partition_index'], '02d') + '-v23')
        if (score / 'submission-intent.json').exists() or (score / 'submission-result.json').exists():
            continue
        refresh_if_due()
        room = capacity(account)
        if room is None:
            run('refresh-capacity', ['python3', '.qa/v21/scripts/poll_final_f0_wave_v23.py'])
            last_poll = time.monotonic()
            room = capacity(account)
        if room is None or room <= 0:
            print(json.dumps(dict(status='PRESERVE_CAPACITY', account=account, owner=score.name)), flush=True)
            break
        code = run('advance-' + score.name, ['python3', '.qa/v21/scripts/advance_one_score_current_v23.py', str(folder)])
        if code:
            # Preserve failed-step evidence for model diagnosis; do not attempt
            # another score with the same account/dependency in this wave.
            break
        run('poll-' + score.name, [remote, wrapper, 'scripts/v21/phase_r_step.py', 'poll', str(score), '--next',
            'Continue unique F0 score ownership on full train-dev; collect original results and audit seals on Kaggle before unchanged gates.'])

record = dict(utc=utc(), status='FINITE_ORIGINAL_F0_WAVE_FINISHED', documents=docs,
              events=events, remote_retries=0, local_metric_calls=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
subprocess.run(['cp', __file__, str(dest / Path(__file__).name)], check=True)
progress('RESULT v23/finite original F0 scoring wave: evidence=' + str(dest / 'receipt.json') + '; inspect each failed observation independently, never retry a metric or job automatically.')
paths = [dest / 'receipt.json', dest / 'events.jsonl', dest / Path(__file__).name, *dest.glob('*.redacted.log')]
checkpoint('v23 checkpoint finite original F0 scoring wave',
           'Inspect wave receipts, keep original jobs running, finish missing full-dev score owners, then run the pinned Kaggle seal audit and F0 gates. F1/F2 remain gated.', paths)
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)
