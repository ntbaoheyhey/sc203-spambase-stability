#!/usr/bin/env python3
"""Read-only registry recall. No eval(), no hidden filtering of failed runs."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from msr_lab.runlog import config_hash, recover_killed


def select_rows(root, run_id=None, query=None):
    with (root/'registry.csv').open(newline='') as handle:
        rows = list(csv.DictReader(handle))
    if run_id:
        rows = [row for row in rows if row['run_id'] == run_id]
    if query:
        predicates = []
        for term in query.split('&'):
            match = re.fullmatch(r'\s*([\w.]+)\s*==\s*([\w.\- /]+|"[^"\n]*"|\x27[^\x27\n]*\x27)\s*', term)
            if not match:
                raise ValueError('Query supports key==literal joined with &, without executable expressions')
            key, value = match.groups()
            value = value.strip().strip('\"\x27')
            if rows and key not in rows[0]:
                raise ValueError(f'Unknown registry column: {key}')
            predicates.append((key, value))
        rows = [row for row in rows if all(row[key].strip('\"') == value for key, value in predicates)]
    return rows


def recall(root, rows):
    output = []
    for row in rows:
        path = (root/row['path']).resolve()
        if path.parent != root.resolve():
            raise ValueError('Registry path escapes results root')
        meta = json.loads((path/'run.json').read_text())
        receipt = json.loads((path/'registry_receipt.json').read_text())
        for name, expected in receipt.get('file_sha256', {}).items():
            if hashlib.sha256((path/name).read_bytes()).hexdigest() != expected:
                raise ValueError(f'Artifact integrity mismatch: {name}')
        if config_hash(meta['config']) != row['config_hash'] or meta['config_sha256'] != row['config_hash']:
            raise ValueError('Config integrity mismatch')
        if (path/'data_manifest.json').exists():
            if hashlib.sha256((path/'data_manifest.json').read_bytes()).hexdigest() != meta['data_manifest_sha256']:
                raise ValueError('Manifest integrity mismatch')
        record = {'registry': row, 'run': meta, 'summary': json.loads((path/'summary.json').read_text())}
        for name in ['metrics_step', 'per_item']:
            with (path/(name+'.csv')).open(newline='') as handle:
                record[name] = list(csv.DictReader(handle))
        record['intermediates'] = [json.loads(line) for line in (path/'intermediates.jsonl').read_text().splitlines()]
        output.append(record)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT/'results/v4')
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument('--run-id')
    choice.add_argument('--query')
    choice.add_argument('--recover-killed', action='store_true')
    parser.add_argument('--format', choices=['json', 'csv', 'markdown'], default='json')
    args = parser.parse_args()
    if args.recover_killed:
        print(json.dumps(recover_killed(args.root)))
        return
    records = recall(args.root, select_rows(args.root, args.run_id, args.query))
    if not records:
        raise SystemExit('No matching registered runs')
    if args.format == 'json':
        print(json.dumps(records, indent=2, ensure_ascii=False, allow_nan=False))
    elif args.format == 'csv':
        rows = [record['registry'] for record in records]
        writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    else:
        fields = ['run_id', 'purpose', 'model', 'seed', 'primary_metric', 'primary_value', 'status', 'wall_seconds']
        print('| '+' | '.join(fields)+' |')
        print('| '+' | '.join(['---']*len(fields))+' |')
        for record in records:
            print('| '+' | '.join(str(record['registry'][key]).replace('|', '\\|') for key in fields)+' |')


if __name__ == '__main__':
    main()
