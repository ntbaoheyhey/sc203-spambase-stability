"""Verify permission/commit chronology without scoring or changing any lock."""
import datetime as dt
import subprocess

import common as c


def timestamp(value):
    return dt.datetime.fromisoformat(value)


def verify(amendment, approval_path, launch_paths):
    approval = c.read(approval_path)
    pin = c.artifact(amendment)
    assert approval['amendment'] == pin
    approved_at = timestamp(approval.get('recorded_utc', approval.get('utc')))
    candidates = subprocess.check_output(
        ['git', 'log', '--reverse', '--format=%H', '--', str(amendment)], text=True).splitlines()
    registered = []
    for commit in candidates:
        content = subprocess.check_output(['git', 'show', commit + ':' + str(amendment)])
        if c.hashlib.sha256(content).hexdigest() == pin['sha256']:
            registered.append(commit)
    assert registered, 'No commit contains the registered bytes'
    revision = registered[0]
    commit_time = timestamp(subprocess.check_output(
        ['git', 'show', '-s', '--format=%cI', revision], text=True).strip())
    launches = []
    for path in launch_paths:
        launch = c.read(path)
        subprocess.run(['git', 'merge-base', '--is-ancestor', revision, launch['commit_sha']], check=True)
        launch_time = timestamp(launch['utc'])
        assert approved_at < launch_time and commit_time < launch_time
        at_launch = subprocess.check_output(
            ['git', 'show', launch['commit_sha'] + ':' + str(amendment)])
        assert c.hashlib.sha256(at_launch).hexdigest() == pin['sha256']
        launches.append({'launch': c.artifact(path), 'launch_commit': launch['commit_sha'],
                         'approval_before_launch': True, 'committed_bytes_before_launch': True})
    assert launches
    return {'amendment': pin, 'first_exact_commit': revision,
            'commit_utc': commit_time.isoformat(), 'approval': c.artifact(approval_path),
            'launches': launches, 'status': 'PASS'}


def main():
    ctx = c.launch('r2-authorization-order-audit', 'scripts/v15/audit_r2_authorization_order.py',
                   device='local-audit')
    c.stop()
    approval = c.read(c.OUT / 'r2-authorization/user-approval.json')
    assert approval['user_message_verbatim'] == (
        'AGREED cho cả S1_CREATE_ONE_MORE_ATTEMPT và MPS_FLOAT32_POSITIONAL_EMBEDDING')
    assert all(approval['permissions'].values())
    assert approval['maximum_additional_s1_create_calls'] == 1
    baseline = c.read(c.OUT / 'r2-authorization/baseline474-user-approval.json')
    assert baseline['user_answer_verbatim'] == 'Cho phép chấm baseline R2 cố định trước'
    assert baseline['fixed_baseline_R2_474_allowed'] is True
    assert baseline['use_test83_for_selection_or_tuning'] is False
    assert baseline['new_method_test83_before_frozen_selection'] is False
    checks = [verify(c.DOCS / 'PREREG_v15_R2_AUTHORIZED.md',
                     c.OUT / 'r2-authorization/user-approval.json',
                     [c.OUT / name for name in ['s1-create-attempt2-launch.json',
                                               'mps-equivalence8-launch.json']] +
                     sorted(c.OUT.glob('mps-shard-s[12]-*-launch.json'))),
              verify(c.DOCS / 'PREREG_v15_R2_BASELINE_AUTHORIZED.md',
                     c.OUT / 'r2-authorization/baseline474-user-approval.json',
                     [c.OUT / 'r2-alt-cpu-score-launch.json'])]
    gate = c.read(c.OUT / 'run-gate-20261107T234821Z.json')
    locks = []
    for pin in gate['locks']:
        assert c.sha(pin['path']) == pin['expected']
        locks.append(c.artifact(pin['path']))
    protected = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', '6f1df45',
        'docs/v14/monday', 'output/pdf/sc203_monday_v14_final.pdf'], text=True).splitlines()
    assert protected
    for path in protected:
        original = subprocess.check_output(['git', 'show', '6f1df45:' + path])
        assert c.sha(path) == c.hashlib.sha256(original).hexdigest()
    result = c.OUT / 'r2-authorization-order-audit.json'
    c.put(result, {'utc': c.now(), 'status': 'PASS', 'checks': checks,
                   'unchanged_locks': locks, 'monday_files_unchanged': len(protected),
                   'network': False, 'new_inference': False, 'new_scoring': False,
                   'approval_timestamp_limit': 'Recorded receipt time, not claimed message timestamp',
                   'final_z': False})
    c.record(ctx, 'v15_r2_authorization_order_audit', [result])
    print({'status': 'PASS', 'launches_checked': sum(len(x['launches']) for x in checks),
           'protected_monday_files': len(protected)})


if __name__ == '__main__':
    main()
