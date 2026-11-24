"""Inventory existing v15 evidence without issuing a premature Final Z.

Only local receipts are read. Missing or failed evidence remains explicit. This
inventory does not certify that every interactive shell/tool call was logged.
"""
import argparse
import datetime as dt
import json
import subprocess
from pathlib import Path

import common as c


def committed_before(prereg, launches):
    registration = c.read(prereg)
    pin = registration['file']
    assert c.sha(pin['path']) == pin['sha256']
    committed = subprocess.check_output(
        ['git', 'show', registration['commit'] + ':' + pin['path']])
    assert c.hashlib.sha256(committed).hexdigest() == pin['sha256']
    checked = []
    for path in launches:
        launch = c.read(path)
        revision = launch['commit_sha']
        subprocess.run(['git', 'merge-base', '--is-ancestor',
                        registration['commit'], revision], check=True)
        assert dt.datetime.fromisoformat(registration['utc']) < dt.datetime.fromisoformat(launch['utc'])
        checked.append({'launch': c.artifact(path), 'commit': revision})
    return {'registration': c.artifact(prereg), 'launches': checked,
            'status': 'PASS', 'meaning': 'Registered bytes committed in ancestor before named launches'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--name', required=True)
    args = parser.parse_args()
    assert c.re.fullmatch(r'[a-z0-9-]+', args.name)
    ctx = c.launch(args.name, 'scripts/v15/prepare_final_z_evidence.py', device='local-audit')
    guard = c.mutex('final-evidence-inventory')
    dest = c.OUT / args.name
    dest.mkdir(exist_ok=False)
    launches, transports, missing_hashes = [], {}, []
    # The inventory contains schema-allowed fields only, never raw responses,
    # authentication headers, signed URLs, or account configuration files.
    for path in sorted(c.OUT.rglob('*-launch.json')):
        row = c.read(path)
        if not isinstance(row, dict) or 'script_sha256_at_launch' not in row:
            continue
        item = {key: row.get(key) for key in ['utc', 'pid', 'phase', 'device', 'script',
                                            'script_sha256_at_launch', 'commit_sha']}
        item['receipt'] = c.artifact(path)
        script = row.get('script')
        item['current_script_hash_matches'] = (
            c.sha(script) == row['script_sha256_at_launch']
            if script and Path(script).is_file() else None)
        if item['current_script_hash_matches'] is not True:
            missing_hashes.append(str(path))
        # Wrapper arguments were redacted at capture; redact again before export.
        command = row.get('parameters', {}).get('command')
        if command:
            item['command_redacted'] = [c.redact(str(part)) for part in command]
        launches.append(item)
    for path in sorted(c.OUT.rglob('*.json')):
        if path.is_relative_to(dest) or any(part in {'local-only', 'metrics', 'original_clap'} for part in path.parts):
            continue
        row = c.read(path)
        if not isinstance(row, dict):
            continue
        candidates = [row] if 'endpoint' in row and 'http_status' in row else row.get('transport', [])
        if not isinstance(candidates, list):
            continue
        for event in candidates:
            if not isinstance(event, dict) or 'http_status' not in event or 'endpoint' not in event:
                continue
            account = event.get('account')
            if account is not None:
                assert account in {'aajayagh', 'lquangnhtt'}, 'Unexpected account label in receipt'
            safe = {key: event.get(key) for key in ['utc', 'account', 'operation', 'endpoint',
                                                  'method', 'http_status', 'automatic_retries']}
            safe = {key: c.redact(value) if isinstance(value, str) else value for key, value in safe.items()}
            endpoint = event['endpoint']
            if c.re.fullmatch(r'/v1/[A-Za-z0-9._/]+', endpoint):
                safe['endpoint'] = endpoint
            identity = json.dumps(safe, sort_keys=True)
            if identity not in transports:
                transports[identity] = dict(safe, evidence=[])
            transports[identity]['evidence'].append(c.artifact(path))
    inventory = dest / 'instrumented-command-inventory.json'
    c.put(inventory, {'utc': c.now(), 'launches': launches,
                     'remote_transport_events': list(transports.values()),
                     'unique_transport_events': len(transports),
                     'script_hash_unverified': missing_hashes,
                     'complete_interactive_history_verified': False,
                     'coverage_limit': 'Instrumented launch and transport receipts only; '
                                       'not a complete transcript of interactive shell or connector calls.',
                     'network_in_this_inventory': False})
    names = {
        'P13v2': 'clap-v2/statistics/result.json',
        'F1_clap_v2': 'clap-v2/f1/result.json',
        'second_model': 'statistics-second-t4-complete/result.json',
        'listening': 'listening/delivery-qa.json',
        'listening_archive': 'listening/operator-package/result.json',
        'band_oracle64': 'statistics-band/result.json',
        'literature': 'literature/reviewed.json',
        'addendum_push': 'checkpoint3-push-verified.json',
        'baseline474': 'r2-alt-cpu-metrics/result.json',
        'baseline_aggregate_audit': 'verify-full-aggregates-baseline.json',
        'baseline_delta_audit': 'verify-baseline-deltas.json',
        'p1_metrics329': 'p1-full-cpu-metrics/result.json',
        'p1_statistics': 'p1-full-statistics/result.json',
        'p1_aggregate_audit': 'verify-full-aggregates-p1.json',
    }
    facts = {}
    for name, relative in names.items():
        path = c.OUT / relative
        if not path.exists():
            facts[name] = {'status': 'PENDING', 'expected_receipt': str(path)}
            continue
        obj = c.read(path)
        fields = ['status', 'P13v2', 'sources', 'completed', 'gate_P1_full', 'passed_candidates',
                  'historical_P13', 'test_scored', 'new_method_test_scored', 'selection_on_test',
                  'human_responses', 'N_locked', 'new_fulltext_count', 'year_2024_2026_count',
                  'before_deadline', 'files_verified', 'ranking_changed']
        facts[name] = {key: obj[key] for key in fields if key in obj}
        facts[name]['receipt'] = c.artifact(path)
    prereg_launches = [c.OUT / name for name in ['clap-core-launch.json', 'clap-core-repair1-launch.json',
        'clap-f1-launch.json', 'band-oracle-launch.json', 'listening-inference-launch.json']
        if (c.OUT / name).exists()]
    assert prereg_launches, 'No scientific launch evidence found'
    ordering = committed_before(c.OUT / 'prereg-commit.json', prereg_launches)
    result = dest / 'readiness.json'
    c.put(result, {'utc': c.now(), 'final_z': False, 'acceptance_verdicts_issued': False,
                   'facts': facts, 'prereg_order_sample': ordering,
                   'instrumented_inventory': c.artifact(inventory),
                   'open_manual_audits': [
                       'D.1-D.12 self-audit and remaining interactive command coverage',
                       'Chronology of all permissions and prospective amendments',
                       'Final ledger/quota/submission reconciliation',
                       'Historical early-stop and semantic-handoff gaps',
                       'Final remote draft/open/unmerged state and push receipts',
                       'Per-line backlog and deadline-or-STOP check before Final Z'],
                   'not_equivalent_to_all_pass': True, 'new_inference_or_metrics': False})
    c.record(ctx, 'v15_' + args.name, [inventory, result])
    print(json.dumps({'output': str(result), 'launches': len(launches),
                      'remote_events': len(transports), 'final_z': False}))
    guard.close()


if __name__ == '__main__':
    main()
