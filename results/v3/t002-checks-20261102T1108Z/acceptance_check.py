"""Check every T002 acceptance criterion against manifests and primary snapshots."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess

root = Path('results/v3/t002-song-ids-20261102T1104Z')
checks = Path('results/v3/t002-checks-20261102T1108Z')
rows = list(csv.DictReader((root / 'pilot_clip_status.csv').open()))
expected = {(split, json.loads(line)['clip_id']) for split in ['validation', 'test']
            for line in Path(f'results/pilot_{split}/manifest.jsonl').read_text().splitlines()}
assert len(rows) == len(expected) == 20
assert {(r['split'], r['clip_id']) for r in rows} == expected
doc = Path('docs/SONG_IDS.md').read_text()
blockers = Path('docs/BLOCKERS.md').read_text()
table = [line for line in doc.splitlines() if line.startswith(('| validation |', '| test |'))]
assert len(table) == len(rows)
for row in rows:
    matches = [line for line in table if line.split('|')[2].strip() == f"`{row['clip_id']}`"]
    assert len(matches) == 1
    cells = [value.strip() for value in matches[0].split('|')[1:-1]]
    assert cells[3] == row['status'] == 'UNVERIFIED'
    assert cells[4] == '—' and row['song_id'] == ''
    assert cells[2] == f"`{row['official_clip_label']}`"
    assert row['source_url'] in cells[6] and row['reason']
    group = [line for line in blockers.splitlines() if line.startswith('| ' + row['blocker_group'] + ' |')]
    assert len(group) == 1 and f"`{row['clip_id']}`" in group[0] and 'Yêu cầu' in group[0]
    if row['split'] == 'test':
        line = int(row['source_url'].split('#L')[-1])
        metadata = json.loads((root / 'challenge_metadata.jsonl').read_text().splitlines()[line - 1])
        assert metadata['file_id'] == row['clip_id'] and 'song_id' not in metadata
assert '250 song clips' in (root / 'msrbench_README.md').read_text()
assert all(option in blockers for option in ['Mapping chính thức', 'Cohort mới có license', 'Nghiên cứu mới dựa trên RawStems'])
summary = json.loads((root / 'summary.json').read_text())
assert summary['pilot_song_overlap'] is None and not summary['confirmation_allowed']
assert all(summary['prior_source_bytes_identical'].values())
for source in json.loads((root / 'sources.json').read_text()):
    assert hashlib.sha256(Path(source['path']).read_bytes()).hexdigest() == source['sha256']
before = json.loads((root / 'preserved_files.json').read_text())
changed = [path for path, sha in before.items() if not Path(path).exists() or hashlib.sha256(Path(path).read_bytes()).hexdigest() != sha]
assert not changed, changed
new_dirs = sorted(Path('results/v3').glob('t002-*'))
checked = [Path('docs/SONG_IDS.md'), Path('docs/BLOCKERS.md'), Path('docs/PROGRESS.md')]
checked += [path for folder in new_dirs for path in folder.rglob('*') if path.is_file()]
for path in checked:
    assert (b'/' + b'Users/') not in path.read_bytes(), path
    assert path.suffix not in {'.flac', '.wav', '.zip'}, path
run = json.loads((checks / 'run.json').read_text())
assert [r['exit_code'] for r in run['commands']] == [0, 0, 2]
coverage = json.loads((checks / 'make_test_coverage.json').read_text())['totals']['percent_covered']
assert coverage >= 90
assert 'SOFTWARE PASS; RESEARCH CHƯA DONE' in (checks / 'final-check-fast.log').read_text()
subprocess.run(['git', 'merge-base', '--is-ancestor', 'origin/research-v2', 'HEAD'], check=True)
subprocess.run(['git', 'diff', '--check'], check=True)
result = {'acceptance_1': 'PASS: exactly 20 pilot clips have status and primary source/reason',
          'acceptance_2': 'PASS: every UNVERIFIED group has clip-specific human action and three options',
          'acceptance_3': 'PASS: all song_id cells empty; clip labels remain separate; overlap is unknown',
          'preserved_file_count': len(before), 'preserved_files_changed': changed,
          'primary_snapshot_hashes_pass': True, 'no_new_user_absolute_paths': True,
          'metadata_download_bytes': summary['downloaded_metadata_bytes'],
          'coverage_percent': coverage, 'check_exit_codes': [0, 0, 2],
          'research_status': 'CHƯA DONE', 'task_status': 'BLOCKED: official identity evidence requires human input',
          'confirmation_open': False, 'command': 'PYTHONPATH=src python .codex-orchestrator/verification/T002-20261102T1103Z/acceptance_check.py'}
(checks / 'acceptance_check.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n')
print(json.dumps(result, indent=2, ensure_ascii=False))
