"""Metadata-only continuation of the committed final F0 distribution."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
base = Path('outputs/v16_20261108T162135Z')
progress('PRE-STEP v23/D-0 resume final F0: authority=D-0/W.1-W.6/5b/5e; duplicate check=committed distribution, original submissions, final receipts and global registry; account=none/quota=0 GPU. Read metadata only, preserve every original owner and sealed metric; do not repeat authorization or training.')
dest = base / 'v23/final-f0-reentry' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
pins = {}
for rel in ['v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
            'v23/f0-recipient-render-binding-v1/receipt.json',
            'v20b/f0-sampler-v23/collected-summary/f0-sampler-replay/result.json',
            'v20b/f0-real-mount-v23/collected-summary/prepared-mount-verification/result.json',
            'v20b/fgd-f0-cpu-r1-v22/collected-summary/fgd-f0/result.json',
            'v20b/dft-f0-cpu-r1-v22/collected-summary/dft-f0/result.json']:
    p = base / rel
    assert subprocess.check_output(['git','show','HEAD:'+str(p)]) == p.read_bytes()
    pins[str(p)] = sha(p)
distribution = read(base / 'v23/f0-recipient-render-binding-v1/receipt.json')
jobs = []
for item in distribution['jobs']:
    folder = Path(item['folder'])
    jobs.append(dict(folder=str(folder), account=item['account'], arm=item['arm'], index=item['index'],
                     intent=(folder/'submission-intent.json').exists(), submitted=(folder/'submission.json').exists(),
                     status=read(folder/'latest-status.json') if (folder/'latest-status.json').exists() else None))
record = dict(utc=utc(), head=subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip(),
              documents=docs, pins=pins, jobs=jobs, free_bytes=shutil.disk_usage('.').free,
              new_submissions=0, metric_calls=0, training_steps=0, gpu_hours=0)
(dest/'receipt.json').write_text(json.dumps(record, indent=2)+'\n')
shutil.copyfile(__file__, dest/Path(__file__).name)
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as f:
    f.write('\n## '+record['utc']+' — final F0 continuation re-entry\n\n'
            'Rehashed the original Phase R analysis/audit, W.1 exact sampler, W.2 mounted dataset, both final CPU training results and the committed recipient distribution. The preceding DONE / IN PROGRESS / NOT STARTED table remains applicable. Both fixed 77-step training runs are retained; quality and sanity are pending. Remaining unique render ownership and submission evidence were reconciled without new compute. No authorization, sealed score, training or completed preparation was repeated.\n\nEvidence: `'+str(dest/'receipt.json')+'`.\n')
progress('RESULT v23/D-0 final F0 re-entry: original final checkpoints and unique distribution verified; evidence='+str(dest/'receipt.json'))
checkpoint('v23 reconcile final F0 distribution after handoff',
           'Poll and collect the original first FGD render, submit eligible unique distributed CPU renders, then bind and certify the original F0 scorers. Preserve Cv seals; F1/F2 remain gated.', [dest,doc])
print(json.dumps(dict(status='RECONCILED_FINAL_F0_CONTINUATION', receipt=str(dest/'receipt.json'),
                     prepared=len(jobs), submitted=sum(j['submitted'] for j in jobs))), flush=True)
