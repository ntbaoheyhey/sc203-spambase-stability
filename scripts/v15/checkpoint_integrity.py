"""Repeatable read-only checkpoint audit, with immutable per-invocation receipts."""
from common import *
import argparse


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    assert re.fullmatch(r'[a-z0-9-]+', args.name)
    ctx = launch(args.name, 'scripts/v15/checkpoint_integrity.py', device='local-audit')
    gate = read(OUT/'run-gate-20261107T234821Z.json')
    locks = [dict(path=p['path'], sha256=sha(p['path']), expected=p['expected']) for p in gate['locks']]
    assert all(p['sha256'] == p['expected'] for p in locks)
    assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'research-v5-panel'
    subprocess.run(['git', 'merge-base', '--is-ancestor', '6f1df45', 'HEAD'], check=True)
    protected = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', '6f1df45',
        'docs/v14/monday', 'output/pdf/sc203_monday_v14_final.pdf'], text=True).splitlines()
    assert all(sha(p) == hashlib.sha256(subprocess.check_output(['git', 'show', '6f1df45:'+p])).hexdigest() for p in protected)
    prefixes = []
    for path in [Path('registry/runs.jsonl'), Path('registry/v14-runs.jsonl'), REGISTRY]:
        assert path.read_bytes().startswith(subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]))
        prefixes.append(str(path))
    rows = [json.loads(line) for line in REGISTRY.read_text().splitlines() if line.strip()]
    assert len(rows) == len({r['run_id'] for r in rows})
    superseded = {(r['supersedes'], p['path']) for r in rows if r.get('supersedes') for p in r.get('superseded_artifacts', [])}
    cache, errors, count = {}, [], 0
    for row in rows:
        for pin in row.get('artifacts', []) + row.get('metrics', []):
            if (row['run_id'], pin['path']) in superseded:
                continue
            if pin['path'] not in cache:
                cache[pin['path']] = sha(pin['path']) if Path(pin['path']).is_file() else None
            count += 1
            if cache[pin['path']] != pin['sha256']:
                errors.append({'run_id': row['run_id'], 'path': pin['path']})
    script_mismatches = []
    for path in sorted(OUT.glob('*-launch.json')):
        value = read(path)
        if 'script' in value and 'script_sha256_at_launch' in value:
            if sha(value['script']) != value['script_sha256_at_launch']:
                script_mismatches.append(str(path))
    receipt = OUT/(args.name+'-result.json')
    status = 'PASS' if not errors and not script_mismatches else 'FAIL'
    put(receipt, {'utc': now(), 'status': status, 'head': ctx['commit_sha'], 'locks': locks,
        'monday_files_preserved': len(protected), 'registry_pins_checked': count,
        'registry_errors': errors, 'registry_append_only': prefixes,
        'launch_script_hash_mismatches': script_mismatches, 'stop': False, 'final_z': False,
        'network_this_audit': False, 'no_live_process_modified': True})
    record(ctx, 'v15_'+args.name, [receipt], status=status.lower())
    print(json.dumps({'status': status, 'pins': count, 'monday_files': len(protected),
                      'errors': errors, 'script_mismatches': script_mismatches}))
    assert status == 'PASS'


if __name__ == '__main__':
    main()
