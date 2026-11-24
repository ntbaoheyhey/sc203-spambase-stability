"""Resume original v23 dispatch and collectors; metadata-only checkpoint."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

docs = reenter()
progress('PRE-STEP v23/D-0 continuation after summary: authority=v23 D-0, W.1-W.6 and 5b; '
         'duplicate check=original committed sampler preparation and live first-submit process, '
         'original CPU identities and active Pareto collector; account=none/quota=0 GPU. '
         'Preserve every live process; inspect metadata only and do not repeat the W authorization.')
base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/session-reentry' / utc().replace(':', '')
dest.mkdir(parents=True, exist_ok=False)
pins = {}
for rel in ['v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
            'v22/f0-sigma-original40-v1/sigma.json', 'v23/sampler-replay-preparation-v1/receipt.json']:
    path = base / rel
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes()
    pins[str(path)] = sha(path)
jobs = {}
for name in ['fgd-f0-cpu-r1-v22', 'dft-f0-cpu-r1-v22', 'blend-dev-source-03-v22', 'f0-sampler-v23']:
    folder = base / 'v20b' / name
    jobs[name] = {n: read(folder / n) for n in ['submission.json', 'latest-status.json', 'submission-result.json']
                  if (folder / n).exists()}
    jobs[name]['collection_present'] = (folder / 'metadata-collection.json').exists()
    jobs[name]['spec_sha256'] = sha(folder / 'spec.json')
processes = [s.replace(str(Path.home()), '<HOME>') for s in
             subprocess.check_output(['ps', '-axo', 'pid,ppid,etime,command'], text=True).splitlines()
             if any(x in s for x in ['submit_sampler_v23.py', 'bounded_observation_v22.py collect-json', 'tools/v16_watch.py'])
             and ' -lc ' not in s]
record = dict(utc=utc(), head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
              documents=docs, evidence_hashes=pins, original_jobs=jobs, observed_processes=processes,
              disk_free_bytes=shutil.disk_usage('.').free, new_submissions=0, new_metrics=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/RECONCILE_v23.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — resumed original dispatch after summary\n\n'
                 'Original W.1 preparation and its single waiting dispatcher are retained; no second submit is started. '
                 'The original Pareto collector serializes account reads and refreshes running peers during collection. '
                 'CPU pilots retain their identities. Rechecked committed Phase R, sigma and preparation bytes. '
                 'This is a metadata-only reconciliation, not a new scientific analysis. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/D-0 continuation: original first-submit dispatcher and Pareto collector preserved; evidence=' +
         str(dest / 'receipt.json') + '; continue W.3 research while account serialization completes.')
checkpoint('v23 resume original dispatcher and preserve active evidence collection',
           'Let the original submit_sampler_v23 dispatcher submit f0-sampler-v23 once; preserve original Pareto collection '
           'and paired CPU pilots. Complete DisCoder novelty correction and encoder-X ablation preparation while waiting. '
           'W.1 pass remains required before any GPU recovery; all compute stays on Kaggle.', [dest, doc])
print(json.dumps(dict(receipt=str(dest / 'receipt.json'), jobs=jobs, processes=processes)), flush=True)
