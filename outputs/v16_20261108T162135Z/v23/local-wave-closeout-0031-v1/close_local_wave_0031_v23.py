"""Preserve completed original reports and local-only checkpoint failures."""
import json
from pathlib import Path
import shutil
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc

documents = reenter()
base = Path('outputs/v16_20261108T162135Z')
wave = base / 'v23/finite-score-waves/2026-11-12T002358.424810+0000'
dest = base / 'v23/local-wave-closeout-0031-v1'
assert not (dest / 'receipt.json').exists()
dest.mkdir(exist_ok=True)
progress('PRE-STEP v23/local finite-wave closeout: authority=5b/fix-1/W.6; duplicate check=finished finite controller events, original collection and all absent submission intents; account=none/GPU=0. Commit completed metadata and local failure evidence only; do not rerun any collector or remote job.')
paths = [dest, wave / 'receipt.json', wave / 'events.jsonl', wave / 'advance_ready_f0_wave_0024_v23.py', *wave.glob('*.redacted.log')]
events = [json.loads(line) for line in (wave / 'events.jsonl').read_text().splitlines()]
failures = []
for event in events:
    if event['returncode'] == 0:
        continue
    log = Path(event['log']).read_text()
    nested = []
    for line in log.splitlines():
        if line.startswith('{'):
            item = json.loads(line)
            if item.get('log'):
                path = Path(item['log'])
                content = path.read_text().replace(str(Path.home()), '<HOME>')
                copied = dest / path.name
                if copied.exists():
                    assert copied.read_text() == content
                else:
                    copied.write_text(content)
                nested.append(dict(path=str(copied), sha256=sha(copied)))
                log += '\n' + content
    assert ('state-checkpoints/2026-11-12T002939.684366+0000/evidence.json' in log
            or "assert not git('diff', '--', 'docs/v21/STATE.md')" in log)
    failures.append(dict(event=event, nested=nested, classification='LOCAL_UNCOMMITTED_STATE_EVIDENCE_GUARD'))
folder = base / 'v20b/fgd-f0-render-09-v23'
summary = read(folder / 'summary-collection.json')
assert summary['status'] == 'COMPLETE'
for pin in summary['files']:
    assert sha(pin['path']) == pin['sha256']
paths += [folder / 'collected-summary', folder / 'selected-downloads.jsonl', folder / 'summary-collection.json', folder / 'latest-status.json']
for name in ('fgd-f0-score-05-v23', 'dft-f0-score-07-v23', 'dft-f0-score-04-v23'):
    prepared = base / 'v20b' / name
    spec = read(prepared / 'spec.json')
    assert sha(spec['script']) == spec['script_sha256']
    binding = base / 'v23' / (name + '-binding-v2')
    assert read(binding / 'receipt.json')['status'] == 'PREPARED_UNIQUE_FINAL_F0_SCORE_OWNER'
    paths += [prepared, *binding.glob('*.json'), *binding.glob('*.py')]
for root in ('selected-collections', 'final-score-access'):
    for candidate in (base / 'v23' / root).glob('2026-11-12T00*'):
        if candidate.name < '2026-11-12T002925':
            continue
        receipt = candidate / 'receipt.json'
        if receipt.exists():
            paths.append(candidate)
record = dict(utc=utc(), status='LOCAL_CHECKPOINT_CHAIN_REPAIRED_ORIGINAL_RESULTS_RETAINED', documents=documents,
              failures=failures, original_fgd09_collection=dict(path=str(folder / 'summary-collection.json'), sha256=sha(folder / 'summary-collection.json')),
              remedy='The completed encoder-X state evidence is committed at 252ae983aa; retain successful metadata/access probes and continue only absent unique submission intents.',
              new_remote_jobs=0, metrics=0, gpu_hours=0)
(dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
shutil.copyfile(__file__, dest / Path(__file__).name)
progress('RESULT v23/local finite-wave closeout: ' + str(len(failures)) + ' local guard failures retained, completed FGD09 and access receipts preserved; evidence=' + str(dest / 'receipt.json'))
checkpoint('v23 close local checkpoint chain without repeating remote work',
           'Run one finite continuation of unique unsubmitted F0 scorers; retain completed render/access receipts and every active remote owner. Full-support F0 gates stay pending.', paths)
print(json.dumps(dict(status=record['status'], failures=len(failures), receipt=str(dest / 'receipt.json'))), flush=True)
