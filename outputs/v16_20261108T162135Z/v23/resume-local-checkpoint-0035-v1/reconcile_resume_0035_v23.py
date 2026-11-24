"""Repair an interrupted local checkpoint, preserving original remote owners."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, sha, utc

base = Path('outputs/v16_20261108T162135Z')
dest = base / 'v23/resume-local-checkpoint-0035-v1'
assert not dest.exists()
assert not Path('STOP').exists()
assert shutil.disk_usage('.').free >= 60_000_000_000
assert not subprocess.check_output(['git', 'diff', '--cached', '--name-only']).strip()
documents = {}
for name in ('docs/v21/STATE.md', 'docs/v20/AUTHORIZATION.md', 'docs/v21/HANDOFF_v21.md', 'docs/v20/PROGRESS.md'):
    documents[name] = sha(name)
subprocess.run(['git', 'pull', '--ff-only'], check=True)
dest.mkdir(parents=True)
progress('PRE-STEP v23/D-0 continuation and local checkpoint closure: authority=D-0/5b/fix-1/W.6; duplicate check=original successful DFT11 submission, finite-wave events and committed final-training/sampler/mount receipts; account=none/GPU=0. Preserve all remote identities, repair local Git-index contention only, and continue unique unsubmitted scores.')

paths = [dest, 'docs/v23/RECONCILE_v23.md', base / 'v20b/dft-f0-score-11-v23', base / 'v20b/kaggle-runs.json', 'registry/v20-runs.jsonl']
for name in ('docs/v21/STATE.md', 'docs/v21/HANDOFF_v21.md'):
    body = Path(name).read_text()
    (dest / (Path(name).name + '.before')).write_text(body)
    paths.extend(Path(p) for p in re.findall(r'`(outputs/[^`]+/evidence.json)`', body))
operation = base / 'v21/operations/2026-11-12T003443.449669+0000'
assert read(operation / 'result.json')['returncode'] == 0
paths.extend([operation / 'result.json', operation / 'command.log'])
identity = read(base / 'v20b/dft-f0-score-11-v23/submission.json')
assert identity['kernel_id'] and identity['version'] == 1 and not identity['error']
wave = base / 'v23/finite-score-waves/2026-11-12T003147.683737+0000'
assert (wave / 'receipt.json').exists()
paths.extend([wave / 'receipt.json', wave / 'events.jsonl', *wave.glob('*.redacted.log'), *wave.glob('*.py')])
diagnostics = []
for event in read(wave / 'receipt.json')['events']:
    if event['returncode'] == 0:
        continue
    outer = Path(event['log']).read_text()
    for line in outer.splitlines():
        if not line.startswith('{'):
            continue
        item = json.loads(line)
        if item.get('log') and Path(item['log']).exists():
            source = Path(item['log'])
            saved = dest / source.name
            saved.write_text(source.read_text().replace(str(Path.home()), '<HOME>'))
            diagnostics.append(dict(path=str(saved), sha256=sha(saved)))

# An external Git reader can briefly own index.lock without the publication
# mutex. Wait only for that local error; never remove a lock or retry a job.
helper = Path('.qa/v20c_commit.py')
old = helper.read_text()
(dest / 'commit-helper.before.py').write_text(old)
needle = "    subprocess.run(['git','add','--',*paths],check=True)"
assert needle in old and 'def add_exact_paths' not in old
replacement = '''    def add_exact_paths():
        import time
        deadline = time.monotonic() + 30
        while True:
            result = subprocess.run(['git', 'add', '--', *paths], text=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if result.returncode == 0:
                return
            if 'index.lock' not in result.stderr or 'File exists' not in result.stderr or time.monotonic() >= deadline:
                sys.stderr.write(result.stderr)
                raise subprocess.CalledProcessError(result.returncode, result.args)
            time.sleep(0.5)
    add_exact_paths()'''
helper.write_text(old.replace(needle, replacement))
subprocess.run(['python3', '-m', 'py_compile', str(helper)], check=True)
shutil.copyfile(helper, dest / 'commit-helper.after.py')

pins = {}
for rel in ('v22/phase-r-combined-v1/analysis.json', 'v22/phase-r-combined-v1/audit.json',
            'v20b/f0-sampler-v23/collected-summary/f0-sampler-replay/result.json',
            'v20b/f0-real-mount-v23/collected-summary/prepared-mount-verification/result.json',
            'v20b/fgd-f0-cpu-r1-v22/collected-summary/fgd-f0/result.json',
            'v20b/dft-f0-cpu-r1-v22/collected-summary/dft-f0/result.json',
            'v20b/encoder-x-cost-v23/collected-summary/encoder-x-cost/result.json'):
    path = base / rel
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), path
    pins[str(path)] = sha(path)
record = dict(utc=utc(), status='RECONCILED_ORIGINAL_F0_AND_LOCAL_CHECKPOINT', documents=documents,
              prior_head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
              original_dft11_identity=identity, original_pins=pins, diagnostics=diagnostics,
              free_bytes=shutil.disk_usage('.').free, new_jobs=0, metric_calls=0, gpu_hours=0,
              remedy='Retain successful remote submit; bounded local git-add index contention wait. No lock deletion, remote retry, scientific change, or seal rewrite.')
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
with Path('docs/v23/RECONCILE_v23.md').open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — inherited F0 continuation reconciled\n\n'
                 '| Item | State | Evidence |\n|---|---|---|\n'
                 '| D-0; Phase R; W.1 replay/bounds; W.2 private mounted cache | DONE | Original committed hashes reverified in receipt below; no repeated computation. |\n'
                 '| W.3 literature, encoder-X contracts and pinned CPU cost | DONE | Original profile hash retained; on-demand exact-window feature policy retained. |\n'
                 '| Matched F0 training | DONE | Both original final CPU checkpoint results retained, fixed 77 steps. |\n'
                 '| F0 rendering, scoring and unchanged independent gates | IN PROGRESS | DFT11 was accepted before a local Git lock interrupted its checkpoint; preserve its original kernel identity. |\n'
                 '| Blend frontier and operations | IN PROGRESS | Original serial Pareto owners and watcher retained. |\n'
                 '| F1 training/ablation/G-F1, V.6 switch, F2 freeze | NOT STARTED | Full F0 quality/sanity gates remain pending. |\n\n'
                 'All earlier completed preparations, authorizations, metric-validity, baselines and research remain retained. No authorization re-recorded. '
                 'Local Git contention is not a remote failure. Evidence: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/D-0 and local checkpoint closure: original DFT11 accepted; local-only contention remedy preserves receipts and seals; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 reconcile original F0 and repair local publication contention',
           'Poll active original F0/Pareto owners; collect terminal summaries once, then submit only missing unique F0 scorers. Full-support audit and unchanged gates run on Kaggle; F1/F2 stay gated.', paths)
print(json.dumps(dict(status=record['status'], receipt=str(dest / 'receipt.json'))), flush=True)
