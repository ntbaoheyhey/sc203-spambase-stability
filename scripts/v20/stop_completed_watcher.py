"""Stop only the status watcher, after committed C* completion metadata."""
import datetime as dt
import fcntl
import json
from pathlib import Path
import subprocess
import time
from finalize_cstar import OUT, DEST, RUN, read, pin, fresh


def alive(pid):
    value = subprocess.run(['ps', '-p', str(pid), '-o', 'stat='], capture_output=True, text=True)
    return value.returncode == 0 and not value.stdout.lstrip().startswith('Z')


def main():
    result_path = DEST / 'result.json'
    assert result_path.read_bytes() == subprocess.check_output(['git', 'show', 'HEAD:' + str(result_path)])
    assert read(result_path)['status'] == 'SELECTED_SCORES_COMPLETE_ANALYSIS_PENDING'
    assert read(result_path)['completed_samples'] == 1400
    assert not Path('STOP').exists()
    controller = read(RUN / 'controller-launch.json')['pid']
    watcher = read(RUN / 'watcher-launch.json')['pid']
    assert not alive(controller)
    assert alive(watcher)
    flag = OUT / 'watch/STOP_WATCHER'
    with flag.open('x') as stream:
        stream.write('v20a C* complete; stop status-only watcher cleanly\n')
    for _ in range(20):
        if not alive(watcher):
            break
        time.sleep(0.5)
    assert not alive(watcher), 'Watcher has not exited; do not kill it'
    snapshot = json.loads((OUT / 'watch/status.jsonl').read_text().splitlines()[-1])
    assert snapshot['watcher_status'] == 'STOPPED_CLEANLY'
    assert snapshot['watcher_pid'] == watcher
    locks = [OUT / 'v19/.selected-launch.lock', OUT / 'b1-selected-test/.lock',
             OUT / 'local-only/b1-selected-test/renders/.lock',
             OUT / 'local-only/b1-selected-test/scores/.lock',
             OUT / 'local-only/watch/singleton.lock']
    for path in locks:
        with path.open('r') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    stamp = dt.datetime.now(dt.timezone.utc).isoformat()
    receipt = dict(utc=stamp, status='STOPPED_CLEANLY', watcher_pid=watcher,
        watcher_alive=False, controller_pid=controller, controller_alive=False,
        root_stop_exists=False, watcher_stop=pin(flag), locks_released=[str(p) for p in locks],
        completion_result=pin(result_path), final_snapshot=snapshot,
        scoring_launched=False, processes_killed=False)
    fresh(DEST / 'watcher-stop.json', receipt)
    with Path('docs/v20/V20A_CSTAR_COMPLETE.md').open('a') as stream:
        stream.write(f'\nWatcher closeout at {stamp}: **STOPPED_CLEANLY** through STOP_WATCHER after the completion commit. Controller and watcher are absent; all five controller/renderer/scorer/watcher locks are released. Root STOP remains absent. Receipt: `v20a/watcher-stop.json`, SHA256 `{pin(DEST / "watcher-stop.json")["sha256"]}`.\n')
    with Path('docs/v20/PROGRESS.md').open('a') as stream:
        stream.write(f'| {stamp} | 1400/1400 | Completion committed; watcher stopped cleanly through STOP_WATCHER; all five locks released; ready for private branch push. |\n')
    print(json.dumps({key: receipt[key] for key in ('utc', 'status', 'watcher_alive', 'controller_alive', 'root_stop_exists')}))


if __name__ == '__main__':
    main()
