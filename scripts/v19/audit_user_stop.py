"""Read-only metadata verification of the explicit user-stop checkpoint."""
import fcntl
import hashlib
import json
from pathlib import Path
import subprocess
from stop_checkpoint import ROOT, DEST, LOCAL, fresh, inventory, now


def read(path):
    return json.loads(Path(path).read_text())


def pin(path):
    path = Path(path)
    return dict(path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def main():
    process_results = []
    for pid in (96105, 89287):
        result = subprocess.run(['ps', '-p', str(pid), '-o', 'stat=,command='],
                                capture_output=True, text=True)
        assert result.returncode == 1 and not result.stdout.strip()
        process_results.append(dict(pid=pid, exists=False))
    checked_locks = []
    for path in (ROOT/'b1-selected-test/.lock', LOCAL/'scores/.lock',
                 ROOT/'local-only/watch/singleton.lock'):
        with path.open('a') as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            checked_locks.append(str(path))
    state = inventory()
    assert state['completed'] == 972 and not state['pending_score_intents']
    samples = []
    for seal in sorted((LOCAL/'samples').glob('*-complete.json')):
        saved = read(seal)
        value = saved['result']
        assert pin(value['path']) == value
        sample = read(value['path'])
        for evidence in sample['evidence']:
            assert pin(evidence['path']) == evidence
        samples.append(dict(sample_id=sample['sample_id'], result=value, seal=pin(seal)))
    metrics = []
    for intent in sorted((LOCAL/'scores').glob('*/*/intent.json')):
        result = intent.parent/'result.json'
        seal = intent.parent/'complete.json'
        result_pin = pin(result)
        assert read(seal) == dict(result_sha256=result_pin['sha256'])
        assert read(intent)['request'] == read(result)['request']
        metrics.append(dict(intent=pin(intent), result=result_pin, seal=pin(seal)))
    pending_renders = []
    for name in state['pending_render_intents']:
        path = Path(name)
        pending_renders.append(dict(intent=pin(path), sample_id=path.parent.name,
            existing_files=[p.name for p in path.parent.iterdir() if p.is_file()]))
    final = read(ROOT/'v19/selected-run-result.json')
    assert final['status'] == 'STOPPED_PART_B'
    assert final['error'] == 'STOP requested; retain all partial files'
    snapshots = [json.loads(s) for s in (ROOT/'watch/status.jsonl').read_text().splitlines() if s.strip()]
    assert snapshots[-1]['watcher_status'] == 'STOPPED_CLEANLY'
    assert Path('STOP').exists() and (ROOT/'watch/STOP_WATCHER').exists()
    fresh(DEST/'completed-evidence-index.json', dict(samples=samples, metric_requests=metrics))
    result = dict(utc=now(), status='USER_STOP_VERIFIED', completed_samples=972,
        expected_samples=1400, remaining_samples=428,
        sample_receipts_verified=len(samples), completed_metric_requests_verified=len(metrics),
        unpersisted_metric_intents=0, pending_renders=pending_renders,
        processes=process_results, released_locks=checked_locks,
        evidence_index=pin(DEST/'completed-evidence-index.json'),
        scoring_result=pin(ROOT/'v19/selected-run-result.json'),
        inner_result=pin(ROOT/'b1-selected-test/attempts/0000/result.json'),
        stop_flag=pin('STOP'), watcher_stop_flag=pin(ROOT/'watch/STOP_WATCHER'),
        watcher_final_snapshot=snapshots[-1],
        no_data_deleted=True, new_scoring_passes=0, new_metric_requests=0,
        scientific_verdict=None, scientific_label='EXPLORATORY',
        note='Metadata and receipt hashes verified; no audio rescoring, aggregate analysis, or new model call. Partial results are not a complete test verdict. Current v19 rules prohibit automatic restart after metric output.')
    fresh(DEST/'result.json', result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('watcher_final_snapshot','released_locks')}))


if __name__ == '__main__':
    main()
