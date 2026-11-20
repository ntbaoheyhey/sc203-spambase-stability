"""Upsert the simple v33 discovery run ledger without inventing compute costs."""
import argparse
import csv
import fcntl
import json
from pathlib import Path

FIELDS = ['id', 'purpose', 'configuration', 'commit', 'dataset', 'key_result', 'gpu_hours']


def record(folder, purpose, configuration, dataset, key_result):
    folder = Path(folder)
    assert folder.parent == Path('outputs/lanes/c4/jobs')
    manifest = json.loads((folder/'manifest.json').read_text())
    gpu = json.loads((folder/'kernel-metadata.json').read_text())['enable_gpu']
    row = dict(id=folder.name, purpose=purpose, configuration=configuration,
               commit=manifest.get('submission_commit', manifest['code_commit']), dataset=dataset,
               key_result=key_result, gpu_hours='' if gpu else '0')
    path = Path('outputs/lanes/c4/RUNS.csv')
    with path.open('a+', newline='') as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        rows = list(csv.DictReader(stream))
        matching = [i for i, old in enumerate(rows) if old['id'] == row['id']]
        assert len(matching) <= 1
        if matching:
            rows[matching[0]] = row
        else:
            rows.append(row)
        stream.seek(0); stream.truncate()
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader(); writer.writerows(rows); stream.flush()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('folder', 'purpose', 'configuration', 'dataset', 'key_result'):
        parser.add_argument(name)
    args = parser.parse_args()
    record(args.folder, args.purpose, args.configuration, args.dataset, args.key_result)
