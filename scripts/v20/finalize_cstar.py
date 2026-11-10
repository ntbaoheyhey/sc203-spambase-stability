"""Close out completed C* receipts using metadata only; never score or analyze."""
import datetime as dt
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess

OUT = Path('outputs/v16_20261108T162135Z')
DEST = OUT / 'v20a'
RUN = DEST / 'restart-01'


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(8 * 1024 * 1024), b''):
            value.update(block)
    return value.hexdigest()


def pin(path):
    return dict(path=str(path), sha256=sha(path))


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                    allow_nan=False).encode()).hexdigest()


def fresh(path, value):
    with Path(path).open('x') as stream:
        stream.write(json.dumps(value, indent=2, allow_nan=False) + '\n')


def main():
    assert subprocess.check_output(['git', 'branch', '--show-current'], text=True).strip() == 'research-v5-panel'
    completed = read(RUN / 'result.json')
    assert completed['status'] == 'SELECTED_SCORES_COMPLETE_ANALYSIS_PENDING'
    assert completed['completed_samples'] == 1400 and completed['new_samples'] == 428
    assert completed['same_pass'] and completed['attempt'] == '0000'
    controller = read(RUN / 'controller-launch.json')
    process = subprocess.run(['ps', '-p', str(controller['pid']), '-o', 'command='],
                             capture_output=True, text=True)
    assert 'scripts/v20/resume_cstar.py' not in process.stdout, 'Controller must exit before closeout'
    assert pin(completed['metadata_audit']['path']) == completed['metadata_audit']
    audit = read(completed['metadata_audit']['path'])
    assert audit['status'] == 'PASS' and audit['samples'] == 1400
    assert audit['sealed_metric_requests'] == 4200
    assert audit['unpersisted_metric_intents'] == audit['duplicate_samples'] == audit['duplicate_metric_requests'] == 0
    assert audit['original_972_samples_unchanged'] and audit['original_2916_metrics_unchanged']
    assert pin(completed['collection']['path']) == completed['collection']
    checked = {}

    def verify_tree(value):
        if isinstance(value, dict):
            if 'path' in value and 'sha256' in value:
                path = value['path']
                if path not in checked:
                    checked[path] = sha(path)
                assert checked[path] == value['sha256'], 'Hash mismatch: ' + path
            for key, item in value.items():
                if key == 'sources' and isinstance(item, dict):
                    for path, expected in item.items():
                        if isinstance(expected, str) and len(expected) == 64:
                            verify_tree(dict(path=path, sha256=expected))
                verify_tree(item)
        elif isinstance(value, list):
            for item in value:
                verify_tree(item)

    frozen = read('FROZEN_SELECTION_v18.json')
    assert Path('FROZEN_SELECTION_v18.json').read_bytes() == subprocess.check_output(
        ['git', 'show', '29e881eb:FROZEN_SELECTION_v18.json'])
    assert digest(frozen['config']) == frozen['config_sha256'] == 'd796ac1c9d9e8fffd5047c2659dbe971bffee06eb2ba26aecc62c1dedb8e22fe'
    assert digest(frozen['environment']) == 'd6d4ab43d1f422fbc4a93fcd2b2cf2a70dff6be8d0927b82b6a966a8d6d255e0'
    assert frozen['scientific_label'] == 'EXPLORATORY' and frozen['selected_test_passes'] == 1
    verify_tree(frozen)
    binding = read(OUT / 'b1-selected-test/binding.json')
    verify_tree(binding)
    verify_tree(read(OUT / 'b1-selected-test/runtime.json'))
    verify_tree(read(binding['canonical']['path']))
    environment = read(OUT / 'local-only/b1-official-validation/execution/binding.json')
    verify_tree({key: environment[key] for key in ('sources', 'model')})
    assert {key: environment[key] for key in ('runtime', 'packages', 'model')} == frozen['environment']
    assert {name: importlib.metadata.version(name) for name in environment['packages']} == environment['packages']
    preflight = read(DEST / 'canonical-preflight.json')
    assert preflight['status'] == 'PASS' and preflight['canonical_numeric_runtime_verified']
    assert audit['freeze'] == preflight['freeze'] == pin('FROZEN_SELECTION_v18.json')
    assert not Path('STOP').exists()
    assert sorted(p.name for p in (OUT / 'b1-selected-test/attempts').iterdir()) == ['0000']

    stamp = dt.datetime.now(dt.timezone.utc).isoformat()
    freeze_audit = dict(utc=stamp, status='PASS', checked_files=checked,
        verified_file_hashes=len(checked), pinned_implementations=len(frozen['implementations']),
        config_sha256=frozen['config_sha256'], environment_sha256=digest(frozen['environment']),
        canonical_packages_verified=True, canonical_numeric_runtime_preflight=pin(DEST / 'canonical-preflight.json'),
        metric_calls=0, criteria_analysis=False)
    fresh(DEST / 'final-freeze-audit.json', freeze_audit)
    failed = read(DEST / 'pre-metric-failure-result.json')
    assert failed['new_metric_results'] == 0
    assert (DEST / 'result.json').read_bytes() == (DEST / 'pre-metric-failure-result.json').read_bytes()
    continuation_cpu = completed['continuation_cpu_seconds_lower_bound']
    failure_cpu = failed['continuation_cpu_seconds_lower_bound']
    prior_cpu = completed['prior_cpu_seconds_lower_bound']
    monitors = [json.loads(line) for line in (DEST / 'monitor.jsonl').read_text().splitlines()]
    times = [dt.datetime.fromisoformat(row['utc']) for row in monitors]
    max_gap = max((b-a).total_seconds() for a, b in zip(times, times[1:]))
    assert max_gap <= 540, 'Monitoring interval exceeded nine minutes'
    result = dict(utc=stamp, status=completed['status'], scientific_label='EXPLORATORY',
        attempt='0000', selected_test_passes=1, same_pass=True,
        initial_samples=972, completed_samples=1400, new_samples=428,
        sources=200, sealed_metric_requests=4200, new_metric_results=1284,
        duplicate_samples=0, duplicate_metric_requests=0, unpersisted_metric_intents=0,
        freeze=audit['freeze'], config_sha256=frozen['config_sha256'],
        environment_sha256=digest(frozen['environment']),
        continuation_result=pin(RUN / 'result.json'), metadata_audit=completed['metadata_audit'],
        final_freeze_audit=pin(DEST / 'final-freeze-audit.json'),
        collection=completed['collection'], original_checkpoint=pin(OUT / 'v19/user-stop/result.json'),
        original_evidence_index=pin(OUT / 'v19/user-stop/completed-evidence-index.json'),
        preserved_pre_metric_failure=pin(DEST / 'pre-metric-failure-result.json'),
        cpu_time=dict(unit='seconds', accounting='lower bound; scorer receipts, not host-wide CPU time',
            original_segment=prior_cpu, pre_metric_failure=failure_cpu,
            successful_continuation=continuation_cpu, v20a_total=failure_cpu+continuation_cpu,
            full_pass_total=prior_cpu+failure_cpu+continuation_cpu),
        continuation_wall_seconds=completed['wall_seconds'], new_gpu_hours=0,
        monitoring=dict(samples=len(monitors), maximum_gap_seconds=max_gap, receipt=pin(DEST / 'monitor.jsonl')),
        deviations=dict(document=pin('docs/v16/OPERATIONAL_DEVIATIONS.md'),
            deterministic_render_reexecuted_once='1971212_deg7', original_render_intent_preserved=True,
            pre_metric_diagnosed_restarts=1, failures_after_new_metric_output=0),
        scientific_verdict=None, criteria_analysis=False,
        note='no C* criteria analysis yet; it is done by S2-lite in v20b')
    temporary = DEST / 'result.json.tmp'
    fresh(temporary, result)
    temporary.replace(DEST / 'result.json')
    report = f'''# v20a C* complete — EXPLORATORY

Completed at {completed['utc']}; metadata closeout at {stamp}.

The same authorized official-test pass, attempt 0000, advanced from **972 to 1400 sealed samples** (+428), covering 200 sources with seven variants each. There are **4200 sealed metric requests** (+1284), 1400 per family. Metadata audit: **PASS**, zero duplicate samples/requests, zero unpersisted metric intents, and no pending renders. The original 972 sample seals and 2916 metric receipts match completed-evidence-index.json byte-for-byte. No second attempt/controller or test pass was started.

Frozen identity and canonical environment passed the preflight and final hash checks; all 30 pinned implementations are unchanged. Final completion audit verified {audit['verified_file_hashes']} file hashes; final freeze/environment audit verified {len(checked)} file hashes.

- Freeze SHA256: `{audit['freeze']['sha256']}`.
- Config SHA256: `{frozen['config_sha256']}`.
- Environment SHA256: `{digest(frozen['environment'])}`.
- Collection SHA256: `{completed['collection']['sha256']}`.
- Metadata audit SHA256: `{completed['metadata_audit']['sha256']}`.
- Original completed-evidence-index SHA256: `{result['original_evidence_index']['sha256']}`.

CPU accounting is a lower bound from scorer receipts: original segment {prior_cpu:.6f} s; initial pre-metric failure {failure_cpu:.6f} s; successful continuation {continuation_cpu:.6f} s. **v20a total: {failure_cpu+continuation_cpu:.6f} s ({(failure_cpu+continuation_cpu)/3600:.6f} CPU-hours); full pass: {prior_cpu+failure_cpu+continuation_cpu:.6f} s ({(prior_cpu+failure_cpu+continuation_cpu)/3600:.6f} CPU-hours).** Successful continuation wall time: {completed['wall_seconds']:.3f} s. Mac CPU only; zero new GPU hours, no Kaggle.

Deviations: deterministic render `1971212_deg7` executed once under the explicit continuation exception, preserving its original intent. The initial continuation failed at the legacy freeze type guard before any new render output or metric request; the one allowed diagnosed restart restored the unchanged v19 adapter registration. Zero failures after new metric output and zero further restarts. Prelaunch parsing/interpreter corrections and their evidence remain in OPERATIONAL_DEVIATIONS.md; no locked item changed. Original stopped and failed receipts remain preserved.

The metadata monitor recorded {len(monitors)} checks with a maximum gap of {max_gap:.3f} seconds, below nine minutes; committed progress entries are in PROGRESS.md. The status-only watcher retains scoring auto-launch disabled. No C* or B1 statistical/criteria analysis was invoked and no aggregate B1 test values were consulted for this continuation. PR #4 remains private, draft and open; no merge or publication.

**no C* criteria analysis yet; it is done by S2-lite in v20b**

Receipts: `outputs/v16_20261108T162135Z/v20a/result.json`, `v20a/restart-01/audit.json`, `v20a/final-freeze-audit.json`, and `b1-selected-test/collection.json`.
'''
    with Path('docs/v20/V20A_CSTAR_COMPLETE.md').open('x') as stream:
        stream.write(report)
    with Path('docs/v20/PROGRESS.md').open('a') as stream:
        stream.write(f'| {stamp} | 1400/1400 | Metadata audit PASS: 4200 sealed metric requests, no duplicates or pending intents; unchanged original evidence; no criteria analysis. |\n')
    print(json.dumps({key: result[key] for key in ('status', 'completed_samples', 'sealed_metric_requests', 'cpu_time')}))


if __name__ == '__main__':
    main()
