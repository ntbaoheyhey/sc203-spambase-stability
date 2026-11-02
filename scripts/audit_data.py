"""Inspect pinned public metadata without running inference or consuming test."""
import argparse
import hashlib
import json
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import requests
from remotezip import RemoteZip


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    sources = []
    for repo in ['yongyizang/RawStems', 'yongyizang/MSRBench', 'MSRChallenge/2025TestSet']:
        response = requests.get('https://huggingface.co/api/datasets/' + repo, timeout=45)
        response.raise_for_status()
        metadata = response.json()
        revision = metadata['sha']
        base = f'https://huggingface.co/datasets/{repo}/resolve/{revision}/'
        files = [item['rfilename'] for item in metadata['siblings']]
        record = {'repo': repo, 'revision': revision, 'file_count': len(files),
                  'metadata_files': [f for f in files if not f.endswith(('.flac', '.zip'))]}
        if repo.endswith('2025TestSet'):
            response = requests.get(base + 'metadata.jsonl', timeout=45)
            response.raise_for_status()
            rows = [json.loads(line) for line in response.text.splitlines()]
            record.update(metadata_sha256=hashlib.sha256(response.content).hexdigest(),
                          row_count=len(rows), fields=sorted(set().union(*(r.keys() for r in rows))),
                          has_verified_song_id=all(bool(r.get('song_id')) for r in rows),
                          vocal_paired_by_subset=dict(Counter(r['subset'] for r in rows
                              if r['instrument'] == 'Vocals' and r['has_target'])))
        if repo.endswith('RawStems'):
            response = requests.get(f'https://huggingface.co/api/datasets/{repo}/tree/{revision}', timeout=45)
            response.raise_for_status()
            tree = response.json()
            (out / 'rawstems_tree.json').write_text(json.dumps(tree, indent=2) + '\n')
            record['archive_bytes'] = {r['path']: r.get('size') for r in tree if r['path'].endswith('.zip')}
            for filename in ['msr_test_set.zip', 'RawStems_1.zip']:
                try:
                    archive = RemoteZip(base + filename, timeout=45)
                    try:
                        members = archive.namelist()
                    finally:
                        archive.close()
                    (out / (filename + '.members.json')).write_text(json.dumps(members, indent=2) + '\n')
                    record[filename] = {'entries': len(members), 'first_members': members[:12]}
                except Exception as error:
                    record[filename] = {'inspection_error': type(error).__name__}
        sources.append(record)
        print(json.dumps(record, ensure_ascii=False), flush=True)
    result = {'retrieved_utc': datetime.now(timezone.utc).isoformat(),
              'command': 'python scripts/audit_data.py --out ' + out.as_posix(),
              'elapsed_seconds': time.perf_counter() - started, 'sources': sources,
              'inference_executed': False}
    (out / 'metadata_audit.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    main()
