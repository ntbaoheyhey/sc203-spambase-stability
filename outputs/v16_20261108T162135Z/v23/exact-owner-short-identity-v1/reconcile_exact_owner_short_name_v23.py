"""Reconcile one rejected request and shorten only its operational identity."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20', 'scripts/v16']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
parent = base / 'v20b/blend-score-owner-01-dataset-exact-r1-v23'
target = base / 'v20b/blend-score-o01-r2-v23'
dest = base / 'v23/exact-owner-short-identity-v1'
assert not dest.exists() and not target.exists()
meta = read(parent / 'spec.json')
assert read(parent / 'submission-result.json')['http_status'] == 400
assert not (parent / 'submission.json').exists()
for name in ('spec.json', 'inputs.json', 'run.py', 'submission-intent.json', 'submission-result.json'):
    path = parent / name
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
assert (parent / 'run.py').stat().st_size < 1_000_000
assert len(meta['ref'].split('/')[1]) > 50 and len(meta['title']) > 50
progress('PRE-STEP v23/rejected exact owner identity: authority=W.6/5e; duplicate check=HTTP400 without returned kernel ID, complete authenticated owner inventory before correction; account=lquangnhtt/read-only/GPU=0. Preserve failed request, verify absence, then shorten metadata only. Source is below one megabyte; excessive title/slug length is a likely cause, not a retained server explanation.')
dest.mkdir(parents=True)
os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home() / '.config/sc203')
from remote_v20c import Session
session = Session(meta['account'], dest / 'transport', {'ListKernels'}, read_only_account_lock=True)
seen = []
try:
    for page in range(1, 101):
        rows = session.api.kernels_list(mine=True, page=page, page_size=100)
        seen.extend(dict(ref=row.ref, title=row.title) for row in rows)
        if len(rows) < 100:
            break
    else:
        raise RuntimeError('Incomplete owner inventory')
finally:
    session.close()
assert not any(row['ref'].removeprefix('/code/') == meta['ref'] for row in seen)
control = read(base / 'v20b/blend-plan-exact-small-v23/spec.json')['ref']
assert any(row['ref'].removeprefix('/code/') == control for row in seen)
record = dict(utc=utc(), status='REJECTED_NO_JOB_VERIFIED_COMPLETE_OWNER_LIST', documents=docs,
    original_folder=str(parent), original_ref=meta['ref'], owner_count=len(seen), listing_pages=page,
    original_slug_length=len(meta['ref'].split('/')[1]), original_title_length=len(meta['title']),
    script_bytes=(parent / 'run.py').stat().st_size,
    sc203_kernels=[row for row in seen if '/sc203-' in row['ref']],
    diagnosis='HTTP400 body unavailable; title and slug exceed 50 characters. Preserve failed request and use a short operational identity with byte-identical script and inputs.',
    metric_calls=0, new_jobs=0, gpu_hours=0)
(parent / 'rejected-no-job.json').write_text(json.dumps(record, indent=2) + '\n')
(parent / 'latest-status.json').write_text(json.dumps(dict(utc=utc(), ref=meta['ref'], status='REJECTED_NO_JOB', evidence=str(parent / 'rejected-no-job.json'))) + '\n')
target.mkdir()
for name in ('run.py', 'inputs.json'):
    shutil.copyfile(parent / name, target / name)
fixed = dict(meta, ref=meta['account'] + '/sc203-v23-blend-o01-r2',
             title='SC203 v23 blend o01 recovery 2', script=str(target / 'run.py'))
assert len(fixed['ref'].split('/')[1]) <= 50 and len(fixed['title']) <= 50
assert sha(fixed['script']) == meta['script_sha256']
assert (target / 'inputs.json').read_bytes() == (parent / 'inputs.json').read_bytes()
(target / 'spec.json').write_text(json.dumps(fixed, indent=2) + '\n')
record.update(prepared_folder=str(target), corrected_ref=fixed['ref'], script_sha256=sha(target / 'run.py'),
              numerical_changes=0, recovery_submission_attempt=2, created_recovery_jobs=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
blocked = Path('docs/v21/BLOCKED.md')
with blocked.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — exact Pareto recovery name\n\n'
        'The dataset-bound recovery request returned HTTP400 and no created job exists in the complete authenticated owner inventory. Script size is below one megabyte; its title and slug exceed 50 characters. Length is a likely cause, not a retained server explanation. A separate short identity preserves the script and input bytes exactly. This is the second recovery submission attempt for original owner 01, with no created recovery or metric so far. Evidence: `' + str(dest / 'receipt.json') + '`. No user decision is needed within the pre-metric recovery allowance.\n')
progress('RESULT v23/rejected exact owner reconciled; short identity prepared with identical script/input bytes; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile rejected Pareto recovery name',
    'Verify private inputs and submit blend-score-o01-r2-v23 once; preserve the rejected original intent and both running F0 gates. Correct future unsubmitted metadata lengths before launch.',
    [dest, target, parent / 'rejected-no-job.json', parent / 'latest-status.json', blocked])
print(json.dumps(dict(status=record['status'], folder=str(target), ref=fixed['ref'])), flush=True)
