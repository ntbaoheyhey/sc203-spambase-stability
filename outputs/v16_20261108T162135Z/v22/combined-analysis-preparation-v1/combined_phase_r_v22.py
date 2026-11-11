"""Audit complete original support, then call the unchanged registered analysis."""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from audit_ablation import EXPECTED, LATENTS
from audit_metric_cache import snapshot

BASE = Path('outputs/v16_20261108T162135Z')
JOBS = BASE/'v20b'
INITIAL = BASE/'v20c/ablation-manifest.json'
EXTENSION = BASE/'v21/phase-r-extension-v1/new-sources.json'
COMBINED = BASE/'v21/phase-r-extension-v1/combined-manifest.json'
ORIGINAL = BASE/'v21/phase-r-final-v1/analysis.json'
DEST = BASE/'v22/phase-r-combined-v1'
PREPARATION = BASE/'v22/combined-analysis-preparation-v1/receipt.json'
CORE = {k: v for k, v in EXPECTED.items() if not k.startswith('codec:')}
FOLDERS = ([JOBS/f'ablation-score-{s}-{p}' for s in (1, 2) for p in range(1, 5)]
           + [JOBS/f'extension-score-{s}-{p}' for s in range(1, 7) for p in (1, 2)])


def committed(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:'+str(path)]) == path.read_bytes(), str(path)


def validate_source(records, latents, source, manifest_rows, initial):
    """Validate a complete cluster before returning its unchanged common rows."""
    assert len(manifest_rows) == 7 and len({r['id'] for r in manifest_rows}) == 7
    assert all(r['source_id'] == source and r['official_split'] == 'train' for r in manifest_rows)
    assert records and all(r['source_id'] == source and r['official_split'] == 'train' for r in records)
    assert len({r['key'] for r in records}) == len(records)
    counts = Counter(r['row'] for r in records)
    sensitivity = {k: v for k, v in counts.items() if k.startswith('sensitivity:')}
    if initial:
        assert len(sensitivity) == 14 and set(sensitivity.values()) == {1}
        assert {k: v for k, v in counts.items() if k not in sensitivity} == EXPECTED
    else:
        assert counts == CORE, 'Extension must contain exactly the registered common rows'
    clean = {r['clean_sha256'] for r in records}
    assert len(clean) == 1
    for row in records:
        assert all(isinstance(row[k], str) and len(row[k]) == 64
                   and set(row[k]) <= set('0123456789abcdef') for k in ('clean_sha256', 'audio_sha256'))
    samples = {r['id'] for r in manifest_rows}
    for name in ('R5', 'R6', 'R7'):
        assert {r['sample_id'] for r in records if r['row'] == name} == samples
    assert len({r['key'] for r in latents}) == len(latents)
    assert Counter(r['row'] for r in latents) == LATENTS
    assert all(r['source_id'] == source for r in latents)
    assert all(r['pcm16_bit_identical'] for r in latents if r['row'] == 'R7')
    return [r for r in records if r['row'] in CORE]


def verify_collection(folder):
    receipt = folder/'metadata-collection.json'
    committed(receipt)
    value = read(receipt)
    assert value['status'] == 'COMPLETE' and value['files']
    pins = {}
    for pin in value['files']:
        path = Path(pin['path'])
        assert path.is_relative_to(folder/'collected') and str(path) not in pins
        assert path.stat().st_size == pin['bytes'] and sha(path) == pin['sha256']
        pins[str(path)] = pin['sha256']
    root = folder/'collected'
    required = [root/'ablation-scored'/n for n in ('result.json', 'metric-audit.json', 'run-lock.json')]
    assert all(str(p) in pins for p in required)
    result, metric, lock = map(read, required)
    assert result['status'] == 'COMPLETE' and result['official_split'] == 'train'
    assert sha(required[1]) == result['metric_audit_sha256']
    assert metric['status'] == 'PASS'
    assert metric['pending_intents'] == metric['changed_imported_results'] == 0
    assert len(metric['new_request_results']) == metric['new_requests']
    assert metric['sealed_requests'] == metric['imported_requests'] + metric['new_requests']
    sealed = snapshot(root)
    assert len(sealed) == metric['sealed_requests']
    assert all(sealed.get(k) == v for k, v in metric['new_request_results'].items())
    for key in sealed:
        for name in ('intent.json', 'result.json', 'complete.json'):
            assert str(root/key/name) in pins
    return result, metric, lock, dict(path=str(required[0]), sha256=sha(required[0]),
        collection_path=str(receipt), collection_sha256=sha(receipt),
        metric_audit_sha256=sha(required[1]), run_lock_sha256=sha(required[2]))


def load_complete():
    """No partial-support scientific summary is possible through this entry point."""
    missing = [p.name for p in FOLDERS if not (p/'metadata-collection.json').exists()
               or not (p/'latest-status.json').exists()
               or read(p/'latest-status.json')['status'] != 'COMPLETE']
    assert not missing, 'Wait for original complete collections: '+', '.join(missing)
    for path in (INITIAL, EXTENSION, COMBINED, ORIGINAL, PREPARATION):
        committed(path)
    preparation = read(PREPARATION)
    for pin in preparation['execution_pins']:
        assert sha(pin['path']) == pin['sha256'], 'Prepared implementation changed'
    old, new, combined, original = map(read, (INITIAL, EXTENSION, COMBINED, ORIGINAL))
    old_ids, new_ids, all_ids = map(lambda v: set(v['sources']), (old, new, combined))
    assert (len(old_ids), len(new_ids), len(all_ids)) == (40, 60, 100)
    assert not old_ids & new_ids and all_ids == old_ids | new_ids
    assert new['initial_manifest']['sha256'] == combined['parent']['sha256'] == sha(INITIAL)
    assert combined['extension']['sha256'] == sha(EXTENSION)
    assert new['trigger']['sha256'] == sha(ORIGINAL)
    assert original['decision_branch'] == 'REGISTERED_EXTENSION_REQUIRED'
    assert original['sources'] == sorted(old_ids)
    manifests = {True: (old, sha(INITIAL)), False: (new, sha(EXTENSION))}
    meta = {r['id']: r for r in combined['rows']}
    assert len(meta) == 700 and len(combined['rows']) == 700
    assert all(r['official_split'] == 'train' for r in meta.values())
    assert meta == {r['id']: r for v in (old, new) for r in v['rows']}
    source_meta = defaultdict(list)
    for row in meta.values():
        source_meta[row['source_id']].append(row)
    assert set(source_meta) == all_ids and all(len(v) == 7 for v in source_meta.values())
    records, latents, evidence = [], [], []
    seen, requests, runtimes = set(), set(), set()
    initial_evidence = {x['path']: x['sha256'] for x in original['evidence']}
    total, dropped, sealed_total = 0, 0, 0
    for folder in FOLDERS:
        is_initial = folder.name.startswith('ablation-')
        manifest, manifest_sha = manifests[is_initial]
        committed(folder/'inputs.json')
        inputs = read(folder/'inputs.json')
        data, audit, lock, pin = verify_collection(folder)
        owned = {r['source_id'] for r in data['rows']}
        assert owned and not owned & seen and len(owned) == data['sources']
        assert owned <= set(manifest['sources'])
        assert owned == set(inputs['source_partition']['sources'])
        assert len(owned) == len(inputs['source_partition']['sources'])
        assert {r['id']: r for r in inputs['rows']} == {k: r for k, r in meta.items() if r['source_id'] in owned}
        assert lock['official_split'] == 'train'
        assert lock['manifest_sha256'] == inputs['manifest_sha256'] == manifest_sha
        runtimes.add(json.dumps({k: v for k, v in lock.items() if k != 'manifest_sha256'}, sort_keys=True))
        assert not requests & set(audit['new_request_results']), 'Duplicate new metric owner'
        requests.update(audit['new_request_results'])
        sealed_total += audit['sealed_requests']
        seen |= owned
        if is_initial:
            assert initial_evidence[pin['path']] == pin['sha256'], 'Original analysis input changed'
        for source in sorted(owned):
            rr = [r for r in data['rows'] if r['source_id'] == source]
            ll = [r for r in data['latents'] if r['source_id'] == source]
            common = validate_source(rr, ll, source, source_meta[source], is_initial)
            records.extend(common)
            latents.extend(ll)
            total += len(rr)
            dropped += len(rr)-len(common)
        assert {r['source_id'] for r in data['latents']} == owned
        evidence.append(pin)
    assert seen == all_ids and len(runtimes) == 1
    assert dropped == 40*17 and len(records) == 100*sum(CORE.values())
    audit = dict(status='PASS', sources=100, records=len(records), latent_records=len(latents),
        original_records_preserved=total, initial_supplement_records_excluded_in_memory=dropped,
        initial_supplement_sources=40, duplicate_source_shards=0, duplicate_record_keys=0,
        missing_records=0, fresh_test_samples=0, r7_hash_mismatches=0,
        new_metric_requests=len(requests), duplicate_new_metric_requests=0,
        sealed_cache_copies=sealed_total, pending_metric_intents=0,
        metric_binding=json.loads(next(iter(runtimes)))['metric_binding'],
        runtime=json.loads(next(iter(runtimes))), manifest_sha256=sha(COMBINED),
        original_analysis=dict(path=str(ORIGINAL), sha256=sha(ORIGINAL)),
        evidence=evidence, metric_calls=0, group_statistics_computed=0,
        scope='100-source common causal support; unchanged original 40-source supplements remain separate')
    return audit, records, latents, sorted(all_ids)


def write_json(path, value):
    with Path(path).open('x') as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write('\n')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['audit', 'analyze'])
    a = p.parse_args()
    reenter()
    # Refuse incomplete support before any intent, statistics or file rewrite.
    audit, records, latents, sources = load_complete()
    DEST.mkdir(exist_ok=True)
    intent = DEST/(a.action+'-intent.json')
    target = DEST/('audit.json' if a.action == 'audit' else 'analysis.json')
    assert not intent.exists() and not target.exists(), 'Reconcile the original stage; never repeat blindly'
    if a.action == 'analyze':
        committed(DEST/'audit.json')
        assert read(DEST/'audit.json') == audit
    progress('PRE-STEP v22/combined Phase R '+a.action+': authority=v22 R.2 and committed extension scope; duplicate check=all twenty original collections/seals, complete common support and absent exclusive stage intent; account=none/quota=0 GPU. Stored-score audit or single unchanged registered analysis; no new metric calls.')
    write_json(intent, dict(utc=utc(), action=a.action, manifest_sha256=sha(COMBINED),
        evidence=audit['evidence'], original_analysis=audit['original_analysis'], metric_calls=0))
    checkpoint('v22 bind combined Phase R '+a.action, 'Execute the sole committed combined '+a.action+' intent.', [intent])
    try:
        if a.action == 'audit':
            value = audit
        else:
            from analyze_ablation import analyze
            value = analyze(records, latents, sources)
            value.update(evidence=audit['evidence'], manifest_sha256=sha(COMBINED),
                combined_audit_sha256=sha(DEST/'audit.json'), original_analysis=audit['original_analysis'],
                supplement_scope='Original 40-source sensitivity and public-codec results retained separately',
                sampling_limitation='One registered extension constrained to existing pure-train shard caches')
        write_json(target, value)
    except Exception as exc:
        failure = DEST/(a.action+'-failure.json')
        write_json(failure, dict(utc=utc(), error_type=type(exc).__name__,
            message=str(exc), stage=a.action, metric_calls=0, automatic_retry=False))
        with Path('docs/v21/BLOCKED.md').open('a') as stream:
            stream.write('\n## '+utc()+' — combined Phase R stage parked\n\n- Item: '+a.action+'.\n- Evidence: `'+str(failure)+'`.\n- Attempts: one original stage, no automatic repeat.\n- Next alternative: diagnose exact saved failure; continue independent preparation.\n- User decision: none for permitted diagnosis; no statistical or integrity waiver.\n')
        progress('RESULT combined Phase R '+a.action+': PARKED; evidence='+str(failure))
        checkpoint('v22 park combined Phase R '+a.action, 'Diagnose preserved stage failure; continue independent work.', [failure, 'docs/v21/BLOCKED.md'])
        raise
    assert sha(ORIGINAL) == audit['original_analysis']['sha256']
    progress('RESULT v22/combined Phase R '+a.action+': COMPLETE; evidence='+str(target)+'; original forty-source result unchanged; metric_calls=0/GPU=0.')
    checkpoint('v22 complete combined Phase R '+a.action,
        'Render combined Phase R report and apply its branch; keep F0 gated until all actual launch prerequisites are bound.' if a.action == 'analyze' else 'Run the single registered combined analysis on the committed PASS audit.', [target])
    print(json.dumps(dict(action=a.action, status=value['status'], sources=100, result=str(target))), flush=True)


if __name__ == '__main__':
    main()
