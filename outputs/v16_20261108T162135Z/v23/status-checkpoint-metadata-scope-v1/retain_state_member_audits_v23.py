"""Avoid repeating historical member audits in a status-only checkpoint.

New collections still receive their original full verification. Scientific
consumers continue to verify every required byte; no scientific code changes.
"""
import fcntl
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import _checkpoint, progress, reenter, sha, utc

documents = reenter()
guard = Path('outputs/v16_20261108T162135Z/local-only/watch/v21-state.lock')
with guard.open('a') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    progress('PRE-STEP v23/status checkpoint metadata scope: authority=W.6/5b/fix-1; duplicate check=existing committed original collection audits; account=none/GPU=0. Retain past member audit receipts rather than rehash all historical outputs at every status update. Newly observed collections and all scientific use retain full hash verification.')
    source = Path('scripts/v21/state_checkpoint.py')
    original = source.read_text()
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(source)]).decode() == original
    dest = Path('outputs/v16_20261108T162135Z/v23/status-checkpoint-metadata-scope-v1')
    dest.mkdir(parents=True, exist_ok=False)
    (dest / 'original_state_checkpoint.py').write_text(original)
    anchor = "    mismatch = bool(previous and head != previous)\n"
    replacement = anchor + '''    # STATE is an administrative snapshot. Preserve the previous committed
    # member-audit evidence for unchanged collection receipts. Consumers still
    # rehash all bytes they use; status snapshots do not repeat scientific audits.
    import re
    prior_collections = {}
    prior_state_pin = None
    prior_state_utc = None
    match = re.search(r'^Evidence: `([^`]+)`', state.read_text(), re.MULTILINE) if state.exists() else None
    if match:
        previous_evidence = Path(match.group(1))
        assert previous_evidence.is_relative_to(base.parent / 'v21/state-checkpoints')
        previous_bytes = previous_evidence.read_bytes()
        assert subprocess.check_output(['git', 'show', 'HEAD:' + str(previous_evidence)]) == previous_bytes
        previous_value = json.loads(previous_bytes)
        prior_state_pin = dict(path=str(previous_evidence), sha256=sha(previous_evidence))
        prior_state_utc = previous_value['utc']
        prior_collections = {j['collection']['path']: j['collection']
                             for j in previous_value['jobs'] if j.get('collection')}
'''
    assert original.count(anchor) == 1
    modified = original.replace(anchor, replacement)
    old = '''            failures = [r['path'] for r in value['files']
                        if not Path(r['path']).is_file() or sha(r['path']) != r['sha256']]
            assert not failures, failures
            collection = dict(path=str(receipt), sha256=sha(receipt),
                              files_verified=len(value['files']), utc=value['utc'])'''
    new = '''            receipt_hash = sha(receipt)
            previous_collection = prior_collections.get(str(receipt))
            reuse = bool(previous_collection and previous_collection['sha256'] == receipt_hash
                         and previous_collection['files_verified'] == len(value['files']))
            if reuse:
                member_verification = previous_collection.get('member_hash_verification',
                    dict(utc=prior_state_utc, evidence=prior_state_pin))
            else:
                failures = [r['path'] for r in value['files']
                            if not Path(r['path']).is_file() or sha(r['path']) != r['sha256']]
                assert not failures, failures
                member_verification = dict(utc=utc, evidence=None)
            collection = dict(path=str(receipt), sha256=receipt_hash,
                              files_verified=len(value['files']), utc=value['utc'],
                              member_hash_verification=member_verification,
                              member_hashes_rechecked_this_snapshot=not reuse)'''
    assert modified.count(old) == 1
    modified = modified.replace(old, new)
    modified = modified.replace("dict(utc=utc, evidence=None)", "dict(utc=utc, evidence=dict(path=str(receipt), sha256=receipt_hash))")
    modified = modified.replace('file hashes PASS', 'original member hashes verified (time in evidence)')
    source.write_text(modified)
    subprocess.run(['python3', '-m', 'py_compile', str(source)], check=True)
    receipt = dict(utc=utc(), documents=documents,
        status='STATUS_CHECKPOINT_RETAINS_ORIGINAL_MEMBER_AUDITS',
        original=dict(path=str(dest/'original_state_checkpoint.py'), sha256=sha(dest/'original_state_checkpoint.py')),
        changed=dict(path=str(source), sha256=sha(source)),
        scope='Status-only metadata: collection receipt hashes and prior audit evidence; full member checks for a newly observed collection. Scientific binders and remote mounted-byte audits unchanged.',
        scientific_changes=0, jobs=0, metric_calls=0, gpu_hours=0)
    (dest/'receipt.json').write_text(json.dumps(receipt, indent=2)+'\n')
    shutil.copyfile(__file__, dest/Path(__file__).name)
    progress('RESULT v23/status checkpoint metadata scope: original audits retained with explicit verification times; unchanged scientific consumers still rehash required inputs; evidence='+str(dest/'receipt.json'))
    _checkpoint('v23 retain original member audits in status snapshots',
        'Continue existing F0 collectors and unique scorer dispatchers. Poll original owners within nine minutes. Verify complete original score seals on Kaggle before unchanged F0 gates.',
        [source, dest])
    print(json.dumps(receipt), flush=True)
