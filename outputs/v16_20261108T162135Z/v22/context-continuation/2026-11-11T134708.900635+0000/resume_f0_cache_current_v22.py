"""Reconcile continuing original cache owners after context handoff."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import checkpoint, progress, read, reenter, sha, utc


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))


def main():
    docs = reenter()
    base = Path('outputs/v16_20261108T162135Z')
    stamp = utc()
    progress('PRE-STEP v22/context continuation: authority=AUTHORIZATION.md:57-67, fix-1/fix-3 and v22; duplicate check=original committed identities, complete collection hashes and live local collectors; account=none/GPU=0. Reconcile successful I/O recovery, full-cache preparation and original native-mono results. No remote replay, metric, training or amendment.')
    auth = Path('docs/v20/AUTHORIZATION.md').read_text()
    for heading in ('## v21c fix-1', '## v21c fix-3 / section 5e', '## v22: reviewer direction'):
        assert auth.count(heading) == 1
    analysis = base / 'v22/phase-r-combined-v1/analysis.json'
    assert read(analysis)['decision_branch'] == 'CODEC_G2_ALLOWED'
    assert len(read(analysis)['sources']) == 100
    assert all(sha(p['path']) == p['sha256'] for p in read(analysis)['evidence'])
    assert read(base / 'v22/phase-r-combined-v1/audit.json')['status'] == 'PASS'
    original = base / 'v20b/ablation-score-2-2/metadata-collection.json'
    assert all(sha(p['path']) == p['sha256'] for p in read(original)['files'])
    jobs = []
    totals = dict(audio=0, ec=0)
    for folder in sorted((base / 'v20b').iterdir()):
        if not folder.is_dir() or not folder.name.startswith(('train-audio-', 'train-ec-', 'blend-dev-', 'f0-profile-', 'f0-cache-')):
            continue
        if not (folder / 'spec.json').is_file():
            continue
        spec = read(folder / 'spec.json')
        row = dict(job=folder.name, account=spec['account'], spec=pin(folder / 'spec.json'),
                   intent=(folder / 'submission-intent.json').exists(),
                   submitted=(folder / 'submission.json').exists(),
                   collected=(folder / 'metadata-collection.json').exists())
        if row['submitted']:
            row['submission'] = pin(folder / 'submission.json')
        if row['collected']:
            collection_file = folder / 'metadata-collection.json'
            tracked = subprocess.run(['git', 'cat-file', '-e', 'HEAD:' + str(collection_file)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
            row['collection'] = pin(collection_file) if tracked else dict(path=str(collection_file), sha256=sha(collection_file), pending_original_collector_checkpoint=True)
            assert all(sha(p['path']) == p['sha256'] for p in read(folder / 'metadata-collection.json')['files'])
        if (folder / 'latest-status.json').exists():
            row['status_observation'] = read(folder / 'latest-status.json')
        for kind in ('audio', 'ec'):
            result = folder / ('collected/train-' + kind + '-owner/result.json')
            if result.exists() and read(result).get('status', '').startswith('COMPLETE_'):
                row['result'] = dict(path=str(result), sha256=sha(result))
                row['sources'] = read(result)['sources']
                totals[kind] += row['sources']
        jobs.append(row)
    processes = []
    for line in subprocess.check_output(['ps', '-axo', 'pid,ppid,etime,command'], text=True).splitlines():
        if ' -lc ' in line or ' -c ' in line or str(Path.home() / '.config/') in line:
            continue
        if any(s in line for s in ('.qa/v21/scripts/', 'tools/v16_watch.py', 'scripts/v20/kaggle_job.py')):
            processes.append(re.sub(r'KGAT_[A-Za-z0-9]+', '<REDACTED>', line.replace(str(Path.home()), '<HOME>')))
    dest = base / 'v22/context-continuation' / stamp.replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    record = dict(utc=stamp, status='RECONCILED_ORIGINAL_CACHE_CONTINUATION', reentry_documents=docs,
        phase_r=pin(analysis), original_collector_receipt=pin(original),
        io_preparation=pin(base / 'v22/cache-io-owner-recovery-v2/receipt.json'),
        jobs=jobs, collected_sources=totals, processes=processes,
        head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        free_bytes=shutil.disk_usage('.').free, amendments_added=0, watcher_restarts=0,
        new_jobs=0, metric_calls=0, gpu_hours=0,
        io_result=pin(base / 'v20b/f0-cache-io-r1-v22/collected/f0-cache-io/result.json'),
        full_cache_preparation=pin(base / 'v22/full-train-cache-execution-preparation-v1/receipt.json'),
        continuation_note='ff-only pull is current. Sole owner-path I/O recovery PASS is committed; remaining cache owners and original collectors are preserved. No repeated amendments or watcher restart.')
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    (dest / 'git-log.txt').write_text(subprocess.check_output(['git', 'log', '--oneline', '1afc4ef3..HEAD'], text=True))
    shutil.copyfile(__file__, dest / Path(__file__).name)
    with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
        stream.write('\n## ' + stamp + ' — original-cache context continuation\n\nEvidence: `' + str(dest / 'receipt.json') + '`; SHA256 `' + sha(dest / 'receipt.json') + '`. Original collector, watcher, jobs and sealed results retained; no amendment repeated.\n\n| Item | State | Evidence / remaining |\n|---|---|---|\n')
        stream.write('| Phase R / fixed baselines / research | DONE | Original committed results retained; 100-source codec branch |\n')
        stream.write('| Shared loader and I/O profile package | DONE | Sole f0-cache-io-r1-v22 PASS collected; complete-cache executor prepared with 39 tests |\n')
        stream.write('| Train audio / EC cache | IN PROGRESS | ' + str(totals['audio']) + '/570 audio sources and ' + str(totals['ec']) + '/570 EC sources collected; preserve running owners |\n')
        stream.write('| Native-mono p04/p11/p17 | IN PROGRESS | Audio COMPLETE; preserve original p17 collector checkpoint; finish sole EC owners |\n')
        stream.write('| Blend frontier | IN PROGRESS | Original first owner COMPLETE; reconcile original partial collection before further transport |\n')
        stream.write('| F0 quality gates / F1 / F2 | NOT STARTED | Complete cache, actual I/O feasibility and immutable matched budgets precede training |\n')
    progress('RESULT v22/context continuation: original evidence rehashed; collected sources=' + json.dumps(totals) + '; no new job or scientific result; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 reconcile continuing original cache owners',
        'Collect original COMPLETE EC owners per account; first-submit only missing native-mono EC owners; bind the prepared full 570-source cache audit, then matched F0 budget after verification.',
        [dest, 'docs/v22/RECONCILE_v22.md'])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), collected_sources=totals, processes=processes)), flush=True)


if __name__ == '__main__':
    main()
