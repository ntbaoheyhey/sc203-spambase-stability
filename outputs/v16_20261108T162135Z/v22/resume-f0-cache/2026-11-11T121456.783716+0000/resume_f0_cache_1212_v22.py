"""Reconcile original F0 cache/profile evidence without repeating any job."""
import json
from pathlib import Path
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
    progress('PRE-STEP v22/resume F0 cache: authority=AUTHORIZATION.md v22 and section 5e; duplicate check=original submission/collection receipts, preserved collector and single amendment entries; account=none/GPU=0. Reconcile synthetic GPU profile and native-mono recovery; no job, download, metric or model call.')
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
    profile = base / 'v20b/f0-profile-v22/collected/f0-profile/result.json'
    assert read(profile)['status'] == 'PASS_SYNTHETIC_MATCHED_DEVICE_PROFILE'
    for p in read(base / 'v20b/f0-profile-v22/metadata-collection.json')['files']:
        assert sha(p['path']) == p['sha256']
    jobs, audio_sources, ec_sources = [], 0, 0
    for folder in sorted((base / 'v20b').iterdir()):
        if not folder.is_dir() or not folder.name.startswith(('train-audio-', 'train-ec-', 'blend-dev-', 'f0-profile-')):
            continue
        spec = read(folder / 'spec.json')
        row = dict(job=folder.name, account=spec['account'], spec=pin(folder / 'spec.json'),
                   intent=(folder / 'submission-intent.json').exists(),
                   submitted=(folder / 'submission.json').exists(),
                   collected=(folder / 'metadata-collection.json').exists())
        if row['submitted']:
            row['submission'] = pin(folder / 'submission.json')
        if row['collected']:
            row['collection'] = pin(folder / 'metadata-collection.json')
            collection = read(folder / 'metadata-collection.json')
            assert all(sha(p['path']) == p['sha256'] for p in collection['files'])
        if (folder / 'latest-status.json').exists():
            row['status_observation'] = read(folder / 'latest-status.json')
        for kind in ('audio', 'ec'):
            result = folder / ('collected/train-' + kind + '-owner/result.json')
            if result.exists() and read(result).get('status', '').startswith('COMPLETE_'):
                row['result'] = pin(result)
                row['sources'] = read(result)['sources']
                if kind == 'audio':
                    audio_sources += row['sources']
                else:
                    ec_sources += row['sources']
        jobs.append(row)
    dest = base / 'v22/resume-f0-cache' / stamp.replace(':', '')
    dest.mkdir(parents=True, exist_ok=False)
    record = dict(utc=stamp, status='RECONCILED_F0_CACHE_PROFILE', reentry_documents=docs,
        phase_r=pin(analysis), preserved_collector=pin(original), profile=pin(profile),
        native_recovery=pin(base / 'v22/native-train-jobs-v2/receipt.json'),
        jobs=jobs, complete_audio_sources=audio_sources, complete_ec_sources=ec_sources,
        head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip(),
        free_bytes=shutil.disk_usage('.').free, amendments_added=0, watcher_restarts=0,
        new_jobs=0, metric_calls=0, gpu_hours=0)
    (dest / 'receipt.json').write_text(json.dumps(record, indent=2) + '\n')
    (dest / 'git-log.txt').write_text(subprocess.check_output(['git', 'log', '--oneline', '1afc4ef3..HEAD'], text=True))
    shutil.copyfile(__file__, dest / Path(__file__).name)
    with Path('docs/v22/RECONCILE_v22.md').open('a') as stream:
        stream.write('\n## ' + stamp + ' — F0 cache/profile continuation\n\nEvidence: `' + str(dest / 'receipt.json') + '`; SHA256 `' + sha(dest / 'receipt.json') + '`. Existing amendments, original collector, watcher, jobs and sealed metrics preserved.\n\n| Item | State | Evidence / remaining |\n|---|---|---|\n')
        stream.write('| Phase R / fixed baselines / research | DONE | Original committed results retained; codec branch on 100 sources |\n')
        stream.write('| Matched synthetic F0 device profile | DONE | `' + str(profile) + '`; real cache I/O still required |\n')
        stream.write('| Train audio / EC cache | IN PROGRESS | ' + str(audio_sources) + '/570 audio sources and ' + str(ec_sources) + '/570 EC sources collected; original running owners preserved |\n')
        stream.write('| Native-mono preparation | DONE | Existing diagnosed p04 recovery and first p11/p17 owners remain unsubmitted |\n')
        stream.write('| Blend frontier | IN PROGRESS | Original first owner COMPLETE; existing collector retained |\n')
        stream.write('| F0 quality gates / F1 / F2 | NOT STARTED | No scientific training result; finish cache, I/O profiling and immutable matched budget first |\n')
    progress('RESULT v22/resume F0 cache: audio=' + str(audio_sources) + '/570, EC=' + str(ec_sources) + '/570; original matched profile PASS; evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 reconcile original F0 cache and device profile',
        'Observe original EC jobs and preserve live blend collector; submit verified unsubmitted EC owners and diagnosed native-mono audio owners once; then profile actual train-cache I/O and bind matched F0 budgets.',
        [dest, 'docs/v22/RECONCILE_v22.md'])
    print(json.dumps(dict(receipt=str(dest / 'receipt.json'), audio_sources=audio_sources, ec_sources=ec_sources)), flush=True)


if __name__ == '__main__':
    main()
