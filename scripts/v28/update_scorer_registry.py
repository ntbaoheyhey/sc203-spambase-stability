"""Materialize per-source scorer provenance without changing immutable job CSVs."""
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import sys
sys.path[:0] = ['.', 'scripts/v25']
from src.v25.toolkit.registry import read_rows
from src.v25.engine.runlog import FIELDS
from prepare_t0 import unpack


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    fields = [*FIELDS, 'source_id', 'scorer_profile', 'scorer_manifest', 'source_csv_sha256']
    rows, pins, seen = [], [], set()
    for path in sorted(Path('outputs/v25/jobs').glob('v26-*-score-*/manifest.json')):
        manifest = json.loads(path.read_text())
        if manifest['status'] != 'COMPLETE':
            continue
        entries = [pin for pin in manifest['outputs'] if Path(pin['path']).name == 'RUN_REGISTRY.csv']
        if not entries:
            continue
        assert sha(path.with_name('run.py')) == manifest['script_sha256']
        spec = unpack(path.with_name('run.py'))['spec']
        if spec.get('item') not in ['k1plus', 'k2', 'k3', 'k5', 'k6', 'k7']:
            continue
        profile = spec.get('scoring_profile', 'position')
        assert profile in ['position', 'decision']
        assert manifest.get('scoring_profile', profile) == profile
        assert spec['source_hashes'] == manifest['source_hashes']
        source_ids = set(spec['source_ids'])
        observed = set()
        for pin in entries:
            assert sha(pin['path']) == pin['sha256']
            with Path(pin['path']).open(newline='') as stream:
                incoming = read_rows(stream)
            for row in incoming:
                assert row['account'] == manifest['account'] and row['code_commit'] == manifest['code_commit']
                details = json.loads(row['other_params_json'])
                sid = details['source_id']
                assert sid in source_ids and row['run_id'] not in seen
                seen.add(row['run_id']); observed.add(sid)
                rows.append(dict(row, source_id=sid, scorer_profile=profile,
                    scorer_manifest=str(path), source_csv_sha256=pin['sha256']))
            pins.append(dict(path=pin['path'], sha256=pin['sha256'], profile=profile,
                manifest=str(path), script_sha256=manifest['script_sha256'], source_ids=spec['source_ids']))
        assert observed == source_ids
    target = Path('outputs/v28/SCORER_RUN_REGISTRY.csv')
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=fields)
    writer.writeheader(); writer.writerows(rows)
    data = stream.getvalue()
    if not target.exists() or target.read_bytes() != data.encode():
        tmp = target.with_suffix('.tmp'); tmp.write_bytes(data.encode()); os.replace(tmp, target)
        receipt = dict(schema=fields, path=str(target), sha256=sha(target), rows=len(rows), inputs=pins,
            original_csvs_changed=False, metric_worker_changed=False, estimator_changed=False)
        target.with_suffix('.index.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(dict(registry=str(target), rows=len(rows), original_csvs_changed=False)))


if __name__ == '__main__':
    main()
