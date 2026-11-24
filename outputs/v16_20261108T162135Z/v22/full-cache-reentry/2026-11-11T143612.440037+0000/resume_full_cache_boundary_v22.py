"""Reconcile the current originals without replaying previous work."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc


def pin(path):
    path = Path(path)
    return dict(path=str(path), sha256=sha(path),
        committed=subprocess.run(['git', 'cat-file', '-e', 'HEAD:' + str(path)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0)


def main():
    docs = reenter()
    root = Path('outputs/v16_20261108T162135Z')
    progress('PRE-STEP v22/full-cache boundary re-entry: authority=AUTHORIZATION.md v22, fix-1/fix-3 and sections 5b/5e; duplicate check=original committed job identities, original collector receipts and active processes; account=none/GPU=0. Preserve the running finite access plan, original EC owners, seals and existing amendments. Reconcile metadata only.')
    auth = Path('docs/v20/AUTHORIZATION.md').read_text()
    for heading in ('## v21c fix-1', '## v21c fix-3 / section 5e', '## v22: reviewer direction'):
        assert auth.count(heading) == 1
    analysis_path = root / 'v22/phase-r-combined-v1/analysis.json'
    analysis = read(analysis_path)
    assert analysis['decision_branch'] == 'CODEC_G2_ALLOWED' and len(analysis['sources']) == 100
    assert all(sha(p['path']) == p['sha256'] for p in analysis['evidence'])
    original = root / 'v20b/ablation-score-2-2/metadata-collection.json'
    assert all(sha(p['path']) == p['sha256'] for p in read(original)['files'])
    plan = read(root / 'v22/full-cache-access-v1/access-plan.json')
    rows = []
    for part in plan['partitions']:
        folder = Path(part['ec_folder'])
        receipt = folder / 'metadata-collection.json'
        row = dict(index=part['index'], sources=len(part['source_ids']),
            ec_ref=part['ec_ref'], identity=pin(folder / 'submission.json'),
            observation=read(folder / 'latest-status.json'), collected=receipt.exists())
        if receipt.exists():
            assert all(sha(p['path']) == p['sha256'] for p in read(receipt)['files'])
            row['collection'] = pin(receipt)
        rows.append(row)
    blend_receipt = root / 'v20b/blend-dev-source-01-v22/metadata-collection.json'
    assert all(sha(p['path']) == p['sha256'] for p in read(blend_receipt)['files'])
    dest = root / 'v22/full-cache-reentry' / utc().replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    result = dict(utc=utc(), status='ORIGINAL_FULL_CACHE_BOUNDARY_RECONCILED', documents=docs,
        phase_r=pin(analysis_path), original_collector=pin(original), ec_owners=rows,
        ec_collected_sources=sum(p['sources'] for p in rows if p['collected']),
        full_support_sources=sum(p['sources'] for p in rows), original_blend_collection=pin(blend_receipt),
        io_profile=pin(root / 'v20b/f0-cache-io-r1-v22/collected/f0-cache-io/result.json'),
        entry_preparation=pin(root / 'v22/paired-f0-entry-preparation-v1/receipt.json'),
        amendments_added=0, watcher_restarts=0, new_jobs=0, metric_calls=0, gpu_hours=0,
        next='Complete original EC collections; finish existing private grants and recipient readback; bind and submit the sole full-cache CPU audit; prepare paired measured budgets. F0 not launched.')
    (dest / 'receipt.json').write_text(json.dumps(result, indent=2) + '\n')
    shutil.copyfile(__file__, dest / Path(__file__).name)
    with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
        stream.write('\n## ' + result['utc'] + ' — resumed full-cache boundary\n\nEvidence: `' + str(dest / 'receipt.json') + '`; SHA256 `' + sha(dest / 'receipt.json') + '`. Earlier complete work and single authorization entries retained.\n\n| Item | State | Evidence / remaining |\n|---|---|---|\n')
        stream.write('| Phase R, baseline report, research | DONE | Original 100-source codec branch and prior committed reports retained |\n')
        stream.write('| Original EC cache | IN PROGRESS | ' + str(result['ec_collected_sources']) + '/570 sources collected; preserve every original owner |\n')
        stream.write('| First blend owner | DONE | Original new-request seals collected; full frontier still incomplete |\n')
        stream.write('| Full-cache audit and matched F0 budgets | IN PROGRESS | Original-cache entry has 8 passing tests; full-support remote audit pending |\n')
        stream.write('| F0 quality / F1 / F2 | NOT STARTED | No training or gate result inferred from software tests |\n')
    progress('RESULT v22/full-cache boundary reconciled: EC collected=' + str(result['ec_collected_sources']) + '/570, first blend collection verified; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 reconcile full-cache and original blend boundary', result['next'], [dest, 'docs/v22/RECONCILE_v22.md'])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), ec_collected_sources=result['ec_collected_sources'])), flush=True)


if __name__ == '__main__':
    main()
