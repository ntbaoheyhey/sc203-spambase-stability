"""Close completed original metadata collection after an ignored-path Git error."""
import fcntl
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, sha, utc

base = Path('outputs/v16_20261108T162135Z')
folder = base / 'v20b/encoder-x-cost-v23'
collection = base / 'v23/selected-collections/2026-11-12T002931.722263+0000'
state_evidence = base / 'v21/state-checkpoints/2026-11-12T002939.684366+0000/evidence.json'
dest = base / 'v23/encoder-x-cost-closure-v1'
assert not dest.exists() and not Path('STOP').exists()
assert shutil.disk_usage('.').free >= 50_000_000_000
progress('PRE-STEP v23/W.3 completed encoder-X profile closure: authority=W.3/W.6/5b/fix-1; duplicate check=original COMPLETE summary collection and saved hashes, no new remote call; account=none/GPU=0. Repair ignored local helper staging only, preserving every downloaded report and original collection receipt.')
dest.mkdir()
allowed = [Path('docs/v20/PROGRESS.md'), Path('docs/v21/STATE.md'), Path('docs/v21/HANDOFF_v21.md'),
           folder / 'collected-summary', folder / 'latest-status.json', folder / 'summary-collection.json',
           folder / 'selected-downloads.jsonl', state_evidence, collection]
with (base / 'local-only/watch/git-publication.lock').open('a') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    staged = subprocess.check_output(['git', 'diff', '--cached', '--name-only', '-z']).split(b'\0')
    staged = [Path(p.decode()) for p in staged if p]
    assert all(any(p == a or a in p.parents for a in allowed) for p in staged), 'Unrelated staged bytes: preserve and inspect'
    before = {str(p): sha(p) for p in staged}
    (dest / 'staged-before.json').write_text(json.dumps(before, indent=2) + '\n')
    if staged:
        subprocess.run(['git', 'restore', '--staged', '--', *map(str, staged)], check=True)
    assert all(sha(p) == h for p, h in before.items())
original = Path('.qa/v21/scripts/collect_f0_reports_v23.py')
assert sha(original) == '5f960b40f94125dd3ebd84d332a50e75ac9fe775700f11580276839a08bd241e'
shutil.copyfile(original, collection / 'original_transport.py')
receipt = read(folder / 'summary-collection.json')
assert receipt['status'] == 'COMPLETE'
for pin in receipt['files']:
    assert sha(pin['path']) == pin['sha256'] and Path(pin['path']).stat().st_size == pin['bytes']
path = folder / 'collected-summary/encoder-x-cost/result.json'
result = read(path)
assert result['status'] == 'PASS_PINNED_ENCODER_X_CPU_COST'
record = dict(utc=utc(), status='ORIGINAL_ENCODER_COST_COLLECTED_AND_RECONCILED',
              result=dict(path=str(path), sha256=sha(path)), original_collection=str(collection / 'receipt.json'),
              local_errors=['First wrapper string-match assertion before remote access',
                            'Ignored .qa source path added to commit arguments after collection succeeded'],
              remedy='Preserve original transport in evidence; unstage only exact task files without changing their bytes; checkpoint exact nonignored paths.',
              remote_retries=0, metric_calls=0, gpu_hours=0, scientific_gate_opened=False)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
doc = Path('docs/v23/RESEARCH_v23.md')
with doc.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — original pinned-weight CPU profile collected\n\n'
                 'The original cementtttt kernel completed the synthetic profile with the pinned Oobleck weights. '
                 'Both adapters retained bit-exact zero initialization and finite outputs; no real audio, optimizer step, scientific metric or GPU was used. '
                 'Measured window forward/backward times were 69.445679496 s for FGD and 83.014789313 s for encoder-X; '
                 'full-window forward times were 80.704056933 s and 88.894833836 s. These are CPU measurements, not GPU or training-quality estimates. '
                 'The saved projection is 676,331,520 bytes per full-resolution float32 feature and 2,698,562,764,800 bytes for 3,990 variants at the assumed 645 padded frames. '
                 'Keep features on demand for the exact padded window; full-clip feature cropping would change the boundary context. '
                 'F1 integration and GPU feasibility remain pending and gated. Evidence: `' + str(path) + '`, SHA256 `' + sha(path) + '`.\n')
reconcile = Path('docs/v23/RECONCILE_v23.md')
with reconcile.open('a') as stream:
    stream.write('\n## ' + record['utc'] + ' — W.3 pinned-weight CPU cost closure\n\n'
                 '| Item | State | Evidence |\n|---|---|---|\n'
                 '| W.3 encoder-X pinned-weight synthetic CPU cost | DONE | `' + str(path) + '`; `' + sha(path) + '` |\n'
                 '| W.3 actual F1 data integration / GPU profile | NOT STARTED | F0 quality gates remain pending |\n\n'
                 'All earlier DONE rows and original F0 training, render and score owners are retained. Local collection/checkpoint errors caused no repeated remote operation. '
                 'Closure receipt: `' + str(dest / 'receipt.json') + '`.\n')
progress('RESULT v23/W.3 cost closure: original CPU profile verified; no scientific gate opened; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 preserve original encoder-X cost and close metadata checkpoint',
           'Continue the existing finite F0 scoring controller; collect only original terminal reports, verify private inputs before unique submits, then audit full 64-source support on Kaggle. F1/F2 remain gated.',
           [dest, collection, state_evidence, folder / 'collected-summary', folder / 'latest-status.json',
            folder / 'summary-collection.json', folder / 'selected-downloads.jsonl', doc, reconcile])
print(json.dumps(record), flush=True)
