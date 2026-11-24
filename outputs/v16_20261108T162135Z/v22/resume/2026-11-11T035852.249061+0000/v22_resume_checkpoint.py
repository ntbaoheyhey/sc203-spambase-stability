"""Reconcile preserved v22 owners and diagnose observed infrastructure only."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, reenter, read, sha, utc

reenter()
base = Path('outputs/v16_20261108T162135Z/v20b')
dest = base.parent/'v22/resume'/utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
progress('PRE-STEP v22/reconcile continuation: authority=AUTHORIZATION.md single v22 entry and section 5e; duplicate check=original dispatcher, intents, original collection hashes and committed identities; account=none, zero GPU. Reuse all original work and authorization entries.')
rows = []
for folder in sorted(base.iterdir()):
    if not folder.name.startswith(('extension-', 'baseline-score-', 'bootstrap-extension-')) or not (folder/'spec.json').exists():
        continue
    spec = read(folder/'spec.json')
    submission = read(folder/'submission.json') if (folder/'submission.json').exists() else {}
    status = read(folder/'latest-status.json') if (folder/'latest-status.json').exists() else {}
    pins = []
    for name in ('spec.json', 'submission.json', 'metadata-collection.json', 'latest-status.json'):
        path = folder/name
        if path.exists():
            pins.append(dict(path=str(path), sha256=sha(path)))
    collection = folder/'metadata-collection.json'
    verified = False
    if collection.exists():
        assert all(sha(pin['path']) == pin['sha256'] for pin in read(collection)['files'])
        verified = True
    rows.append(dict(name=folder.name, account=spec['account'], ref=spec['ref'], kernel_id=submission.get('kernel_id'),
        status=status.get('status', 'SUBMITTED_NOT_POLLED' if submission else 'PREPARED_NOT_SUBMITTED'),
        observed_utc=status.get('utc'), collection_verified=verified, evidence=pins))
probe = base/'bootstrap-extension-cuda-sir/collected/cuda-probe/result.json'
assert read(probe)['status'] == 'FAIL_PINNED_CUDA_T4_SYNTHETIC'
assert read(probe)['scientific_metrics'] == read(probe)['audio_reads'] == read(probe)['pretrained_models'] == 0
assert read(probe)['error_type'] == 'FileNotFoundError' and 'nvidia-smi' in read(probe)['message']
transport_logs = [base.parent/'v21/operations'/name/'command.redacted.log' for name in
    ('bounded-observation-2026-11-11T030003.899204+0000', 'bounded-observation-2026-11-11T031114.581182+0000')]
assert all('RemoteDisconnected' in p.read_text() for p in transport_logs)
result = dict(utc=utc(), status='RECONCILED_ORIGINAL_OWNERS', head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
    rows=rows, cuda_probe=dict(path=str(probe),sha256=sha(probe)),
    diagnosis='Original sirvesta128 synthetic probe has no nvidia-smi executable. GPU availability was not proved; phone verification/root platform cause remains unknown. Do not repeat scientific GPU work there without a concrete passing remedy.',
    collection_transport=[dict(path=str(p),sha256=sha(p)) for p in transport_logs],
    transport_remedy='Original collector resumes only missing files. HTTPAdapter timeout is capped after remote.Session overwrites Session.send timeout; complete files and interrupted partials retained; no retries or new metrics.',
    gpu_hours=0, metric_calls=0, permission_writes=0, authorization_entries_added=0,
    next_alternative='Inspect original train-only extension-audio-3 hash-pinned outputs for a minimal private byte-preserving transfer to a previously working GPU account; announce exact Mac transfer size before downloading.')
(dest/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')
shutil.copyfile(__file__,dest/'v22_resume_checkpoint.py')
with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
    stream.write('\n## '+result['utc']+' — continuation reconciliation\n\nLatest observed original-owner states below supersede the initial owner table; terminal job status alone is not collection completion. Every completed metadata collection was hash-verified again. No job was resubmitted and no sealed metric was requested. Single v22 authorization remains unchanged.\n\nEvidence: `'+str(dest/'receipt.json')+'` (SHA256 `'+sha(dest/'receipt.json')+'`).\n\n| Owner | State | Metadata collection | Last status UTC |\n|---|---|---|---|\n')
    for row in rows:
        stream.write('| '+row['name']+' | '+row['status']+' | '+('DONE / hashes verified' if row['collection_verified'] else 'IN PROGRESS' if row['kernel_id'] else 'NOT STARTED')+' | '+str(row['observed_utc'] or 'unknown')+' |\n')
    stream.write('\nPhase R combined analysis and F0/F1/F2 are still unopened. Both private score-4 owners now have distinct original submission receipts. Prior dispatcher remains the sole submission controller for its pass; preserve any remaining local process.\n')
with Path('docs/v21/BLOCKED.md').open('a') as stream:
    stream.write('\n## '+result['utc']+' — original-owner CUDA probe failed; private transfer alternative\n\n- Item: sirvesta128 synthetic GPU probe did not find nvidia-smi; GPU usability is not established. Phone verification and the platform root cause are unproven.\n- Evidence: `'+str(probe)+'`; diagnosis and original hashes in `'+str(dest/'receipt.json')+'`.\n- Attempts: one original pre-metric render failure and one synthetic probe; the prepared mnh recovery remains unsubmitted.\n- Next alternative: inspect exact original train-only audio output hashes/sizes, then minimally transfer unchanged private assets to a proven GPU owner if needed. Reuse verified local bytes; no scientific regeneration, public sharing or new HF audio.\n- User decision: none for authorized private transfer within the disk/provenance boundaries; any account verification that ultimately requires the user stays parked.\n\nThe two original baseline dev4 collectors disconnected at signed storage GET. Complete files remain. A locally repaired bounded transport resumes only missing metadata under the same account mutex; no remote job or sealed metric is repeated.\n')
progress('RESULT v22/continuation reconciled original owners and CUDA/metadata-transport diagnoses; no duplicate authorization, job or metric. Evidence='+str(dest/'receipt.json'))
checkpoint('v22 reconcile continuation and infrastructure evidence', 'Finish original metadata collectors; privately route missing render-3 inputs with verified hashes; continue matched DFT design and full-text research. F0 remains closed.', [dest, 'docs/v22/RECONCILE_v22.md', 'docs/v21/BLOCKED.md'])
print(json.dumps(dict(status=result['status'],receipt=str(dest/'receipt.json'))),flush=True)
