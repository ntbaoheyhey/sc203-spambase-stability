"""Light local JSON inventory of original ownership and infrastructure failures."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
dest = base/'v23/pareto-failure-inventory'/utc().replace(':','')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v23/original Pareto failure inventory: authority=D-0/W.6/5e; duplicate check=frozen original owner bindings and collected terminal JSON only; account=none/GPU=0. Classify pre-metric failures and preserve unsubmitted owners; no metric analysis, tests, submit, download or recovery.')
binding = base/'v23/frozen-pareto-score-binding-v1/receipt.json'
assert subprocess.check_output(['git','show','HEAD:'+str(binding)]) == binding.read_bytes()
rows = []
for owner in read(binding)['jobs']:
    folder = Path(owner['folder'])
    inputs = read(folder/'inputs.json')
    row = dict(folder=str(folder), kind=owner['kind'], account=read(folder/'spec.json')['account'],
               request_owner=inputs['render_owner'], state='NEVER_SUBMITTED', classification='HOLD_ORIGINAL_GLOBAL_SEARCH_TEMPLATE')
    if (folder/'submission.json').exists():
        row['identity'] = read(folder/'submission.json')
        latest = read(folder/'latest-status.json') if (folder/'latest-status.json').exists() else {}
        row['state'] = latest.get('status','SUBMITTED_UNOBSERVED')
        row['classification'] = 'PRESERVE_ORIGINAL_OWNER'
        collection = folder/'summary-collection.json'
        failure = folder/'collected-summary/pareto-launch-failure.json'
        if row['state'] == 'ERROR' and collection.exists() and failure.exists():
            for p in [collection, failure]:
                assert subprocess.check_output(['git','show','HEAD:'+str(p)]) == p.read_bytes()
            value = read(failure)
            row['failure'] = dict(path=str(failure),sha256=sha(failure), report=value)
            known = ((value.get('stage') == 'certified-scoring' and value.get('error_type') == 'ValueError'
                      and value.get('guard') == 'Missing or ambiguous original rendered waveforms')
                     or (value.get('stage') == 'offline-bootstrap' and value.get('error_type') == 'PermissionError'))
            roots = ['blend-parallel-scored','f0-supplemental-pq']
            score_files = [str(p) for root in roots for p in (folder/'collected-summary'/root).glob('*.json')]
            row['score_report_files'] = score_files
            row['classification'] = 'PREMETRIC_SCOPED_RECOVERY_CANDIDATE' if known and not score_files else 'PARK_FOR_SEPARATE_DIAGNOSIS'
    rows.append(row)
record = dict(utc=utc(), documents=docs, binding=dict(path=str(binding),sha256=sha(binding)),
              owners=rows, scientific_calls=0, gpu_hours=0, new_jobs=0,
              limitation='A candidate classification is not launch approval: requires passing direct-mount certificate, full original absence/identity checks and frozen-request verification at recovery binding.')
(dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
progress('RESULT v23/original Pareto failure inventory retained; evidence='+str(dest/'receipt.json'))
checkpoint('v23 inventory original Pareto failure stages',
    'Collect direct mount probe; bind only verified pre-metric recoveries after PASS. Preserve all original running gates, complete seals and unused templates.', [dest])
print(json.dumps(dict(receipt=str(dest/'receipt.json'), owners=[dict(job=Path(r['folder']).name,state=r['state'],classification=r['classification']) for r in rows])),flush=True)
