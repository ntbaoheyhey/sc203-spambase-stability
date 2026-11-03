"""Bounded primary-metadata audit; never fetch or score audio."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import urllib.request

from msr_lab.provenance import run_directory, write_json

parser = argparse.ArgumentParser()
parser.add_argument('--out', required=True)
args = parser.parse_args()
out = Path(args.out)
bench = '1b7087548d99cda8cec39be8525532bf67cce2af'
challenge = '03537c31013126c7f6426f2966a4e9edc66c6ecc'
raw = 'df8b2289f38a82c37a7ca04944fc2deaf52fb62e'
kit = '70b715d9f543993d458a6f5fa1600c8b9b2b1c35'
sources = []
total = 0


def fetch(url, name):
    global total
    req = urllib.request.Request(url, headers={'User-Agent': 'SC203-primary-metadata-audit'})
    with urllib.request.urlopen(req, timeout=30) as response:
        payload = response.read(5_000_001)
        assert len(payload) <= 5_000_000, 'Metadata exceeds per-file budget'
        total += len(payload)
        assert total <= 20_000_000, 'Metadata exceeds total budget'
        (out / name).write_bytes(payload)
        sources.append({'url': url, 'path': str(out / name), 'bytes': len(payload),
                        'sha256': hashlib.sha256(payload).hexdigest(),
                        'retrieved_utc': datetime.now(timezone.utc).isoformat()})
    return payload


with run_directory(out, f'PYTHONPATH=src python {__file__} --out {out}',
                   kind='primary_metadata_only_song_identity_audit') as record:
    shutil.copyfile(__file__, out / 'audit_sources.py')
    preserved = {}
    for root in ['results', 'demo', 'report']:
        for path in Path(root).rglob('*'):
            if path.is_file() and out not in path.parents:
                preserved[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    write_json(out / 'preserved_files.json', preserved)
    for repo, rev, name in [('yongyizang/MSRBench', bench, 'msrbench'),
                            ('MSRChallenge/2025TestSet', challenge, 'challenge'),
                            ('yongyizang/RawStems', raw, 'rawstems')]:
        fetch(f'https://huggingface.co/datasets/{repo}/resolve/{rev}/README.md', name + '_README.md')
        fetch(f'https://huggingface.co/api/datasets/{repo}/revision/{rev}', name + '_pinned_info.json')
        fetch(f'https://huggingface.co/api/datasets/{repo}', name + '_current_info.json')
    fetch(f'https://huggingface.co/datasets/MSRChallenge/2025TestSet/resolve/{challenge}/metadata.jsonl', 'challenge_metadata.jsonl')
    for name in ['README.md', 'data/README.md', 'data/data_split/Voc_train.txt', 'data/data_split/Voc_test.txt']:
        fetch(f'https://raw.githubusercontent.com/yongyizang/MSRKit/{kit}/{name}', 'kit_' + name.replace('/', '_'))
    fetch(f'https://api.github.com/repos/yongyizang/MSRKit/git/trees/{kit}?recursive=1', 'kit_tree.json')
    fetch('https://api.github.com/repos/yongyizang/MSRKit/commits/HEAD', 'kit_current_commit.json')
    meta = [json.loads(line) for line in (out / 'challenge_metadata.jsonl').read_text().splitlines()]
    indexed = {row['file_id']: (line, row) for line, row in enumerate(meta, 1)}
    pilot_rows = []
    for split in ['validation', 'test']:
        manifest = Path(f'results/pilot_{split}/manifest.jsonl')
        for line in manifest.read_text().splitlines():
            item = json.loads(line)
            label = item['clip_id'].split('_DT')[0] if split == 'validation' else item['clip_id']
            if split == 'test':
                locator, metadata = indexed[item['clip_id']]
                assert metadata['instrument'] == 'Vocals' and metadata['has_target']
                assert item['condition'] == metadata['subset']
                group = 'CH-NB' if metadata['subset'] == 'non-blind' else 'CH-STR'
                url = f'https://huggingface.co/datasets/MSRChallenge/2025TestSet/blob/{challenge}/metadata.jsonl#L{locator}'
                reason = 'Only file_id and technical metadata; no original song identifier or clip interval.'
            else:
                group = 'MSRB-' + label
                url = f'https://huggingface.co/datasets/yongyizang/MSRBench/blob/{bench}/README.md#folder-structure'
                reason = 'README calls 250 song clips song_ids; no original-song crosswalk or cross-release identity.'
            pilot_rows.append({'split': split, 'clip_id': item['clip_id'], 'official_clip_label': label,
                               'song_id': '', 'status': 'UNVERIFIED', 'blocker_group': group,
                               'source_url': url, 'reason': reason})
    with (out / 'pilot_clip_status.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(pilot_rows[0]))
        writer.writeheader()
        writer.writerows(pilot_rows)
    train = {Path(line).name for line in (out / 'kit_data_data_split_Voc_train.txt').read_text().splitlines() if line}
    test = {Path(line).name for line in (out / 'kit_data_data_split_Voc_test.txt').read_text().splitlines() if line}
    old = Path('results/v2/song-ids-20261102')
    prior_matches = {}
    for fresh, prior in [('kit_data_data_split_Voc_train.txt', 'official/Voc_train.txt'),
                          ('kit_data_data_split_Voc_test.txt', 'official/Voc_test.txt'),
                          ('challenge_metadata.jsonl', 'official/challenge_metadata.jsonl')]:
        prior_matches[fresh] = (out / fresh).read_bytes() == (old / prior).read_bytes()
    archive_rows = list(csv.DictReader((old / 'rawstems_vocal_tracks.csv').open()))
    archive_songs = {row['song_id'] for row in archive_rows}
    summary = {
        'pilot_clips': len(pilot_rows), 'pilot_verified': 0, 'pilot_unverified': len(pilot_rows),
        'pilot_song_overlap': None, 'confirmation_allowed': False,
        'challenge_rows': len(meta), 'challenge_fields': sorted({key for row in meta for key in row}),
        'rawstems_official_train_roster': len(train), 'rawstems_official_test_roster': len(test),
        'rawstems_roster_overlap': sorted(train & test),
        'inherited_archive_roster_train_matches': len(train & archive_songs),
        'inherited_archive_roster_test_matches': len(test & archive_songs),
        'archive_inventory_reused': str(old / 'rawstems_vocal_tracks.csv'),
        'archive_inventory_refetched': False, 'audio_downloaded': False,
        'prior_source_bytes_identical': prior_matches,
        'release_revision_check': {
            name: {'pinned': rev, 'current': json.loads((out / (name + '_current_info.json')).read_text())['sha']}
            for name, rev in [('msrbench', bench), ('challenge', challenge), ('rawstems', raw)]},
        'kit_revision_check': {'pinned': kit, 'current': json.loads((out / 'kit_current_commit.json').read_text())['sha']},
        'downloaded_metadata_bytes': total,
        'interpretation': 'No verified pilot song mapping in inspected primary metadata; empty IDs do not prove disjoint songs.'}
    write_json(out / 'sources.json', sources)
    write_json(out / 'summary.json', summary)
    record.update(downloaded_metadata_bytes=total, audio_downloaded=False, confirmation_open=False,
                  randomization='none; seed is null', archive_inventory_refetched=False)
    print(json.dumps(summary, indent=2))
