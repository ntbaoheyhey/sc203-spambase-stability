"""Repair local state layout without touching job or scientific evidence."""
import json
from pathlib import Path
import py_compile
import shutil
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import progress, sha, utc

path = Path('scripts/v21/state_checkpoint.py')
dest = Path('outputs/v16_20261108T162135Z/v23/state-layout-repair') / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/local state layout repair: authority=5b/fix-1/W.6; duplicate check=original live job identities retained, no remote request; account=none/quota=0 GPU. More active jobs overflowed the 60-line STATE limit. Group display rows by account while retaining every identity, timestamp, status, session bound and original evidence receipt.')
before = sha(path)
shutil.copyfile(path, dest / 'state_checkpoint.before.py')
source = path.read_text()
marker = '    assert len(lines) <= 60, len(lines)\n'
assert source.count(marker) == 1
replacement = '''    if len(lines) > 60:
        # Compact only the display: preserve every original job field and
        # the complete per-job evidence in the timestamped JSON above.
        table_start = next(i for i, line in enumerate(lines) if line.startswith('| Account |'))
        table_end = next(i for i in range(table_start + 2, len(lines)) if not lines[i].startswith('|'))
        groups = {}
        for job in display_jobs:
            groups.setdefault(job['account'], []).append(job)
        compact = []
        for account, group in groups.items():
            columns = [[account], [], [], [], [], []]
            for job in group:
                collected = job['collection']
                columns[1].append(f"{job['ref']} / {job['kernel_id']}")
                columns[2].append(job['submitted_utc'])
                columns[3].append(f"{job['status']} / {job['status_utc']}")
                columns[4].append(f"unknown / {job['session_timeout_s']}s from start")
                columns[5].append(f"{collected['files_verified']} file hashes PASS" if collected else 'INCOMPLETE / no receipt')
            compact.append('| ' + ' | '.join('<br>'.join(column) for column in columns) + ' |')
        lines[table_start + 2:table_end] = compact
    assert len(lines) <= 60, len(lines)
'''
path.write_text(source.replace(marker, replacement))
py_compile.compile(str(path), doraise=True)
record = dict(utc=utc(), status='REPAIRED_LOCAL_STATE_DISPLAY_ONLY', before_sha256=before,
              after_sha256=sha(path), path=str(path), retained_fields='all original job identities and display fields',
              remote_calls=0, metric_calls=0, gpu_hours=0, test_execution=False)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/local state layout repair: syntax compiled; original code retained; evidence=' + str(dest / 'receipt.json') + '. Pending completed operations need checkpoint reconciliation only, never resubmission.')
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)
