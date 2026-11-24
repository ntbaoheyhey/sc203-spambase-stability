"""Metadata-only completeness audit before any causal group analysis."""
import argparse
import collections
import hashlib
import json
from pathlib import Path

EXPECTED = {
    'R0': 1, 'R1': 1, 'R2': 1, 'R2-MS': 1, 'R2-MS-GPU': 1,
    'R3': 3, 'R3-float': 3, 'R3-steps25': 1, 'R3-steps25-float': 1,
    'R4': 7, 'R5': 7, 'R6': 7, 'R7': 7, 'R7-float': 7,
    'codec:SAME-L': 1, 'codec:DAC-44k': 1, 'codec:EnCodec-48k': 1,
}
LATENTS = {'R3': 3, 'R3-steps25': 1, 'R7': 7}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit(manifest_path, folders):
    manifest = json.loads(Path(manifest_path).read_text())
    expected = set(manifest['sources'])
    assert len(expected) == len(manifest['sources'])
    rows_by_source = collections.defaultdict(list)
    latents_by_source = collections.defaultdict(list)
    seen = set()
    evidence = []
    bindings = set()
    builds = set()
    new_requests = set()
    sealed_total = imported_total = 0
    for folder in map(Path, folders):
        assert json.loads((folder/'latest-status.json').read_text())['status'] == 'COMPLETE'
        root = folder/'collected'
        path = root/'ablation-scored/result.json'
        data = json.loads(path.read_text())
        assert data['status'] == 'COMPLETE' and data['official_split'] == 'train'
        audit_path = root/'ablation-scored/metric-audit.json'
        assert digest(audit_path) == data['metric_audit_sha256']
        metric_audit = json.loads(audit_path.read_text())
        assert metric_audit['status'] == 'PASS'
        assert metric_audit['pending_intents'] == metric_audit['changed_imported_results'] == 0
        keys = set(metric_audit['new_request_results'])
        assert len(keys) == metric_audit['new_requests']
        assert not keys & new_requests, 'Repeated new metric request across source jobs'
        new_requests |= keys
        assert metric_audit['sealed_requests'] == metric_audit['imported_requests'] + len(keys)
        sealed_total += metric_audit['sealed_requests']
        imported_total += metric_audit['imported_requests']
        sources = {r['source_id'] for r in data['rows']}
        assert sources and not sources & seen
        assert len(sources) == data['sources']
        seen |= sources
        spec = json.loads((folder/'inputs.json').read_text())
        assert sources == set(spec['source_partition']['sources'])
        assert spec['manifest_sha256'] == digest(manifest_path)
        lock = json.loads((root/'ablation-scored/run-lock.json').read_text())
        assert lock['manifest_sha256'] == digest(manifest_path)
        assert lock['official_split'] == 'train'
        bindings.add(lock['metric_binding'])
        builds.add(json.dumps(lock['visqol'], sort_keys=True))
        for r in data['rows']:
            assert r['official_split'] == 'train'
            assert len(r['audio_sha256']) == len(r['clean_sha256']) == 64
            rows_by_source[r['source_id']].append(r)
        for r in data['latents']:
            latents_by_source[r['source_id']].append(r)
        evidence.append(dict(path=str(path), sha256=digest(path),
                             metric_audit_sha256=digest(audit_path),
                             run_lock_sha256=digest(root/'ablation-scored/run-lock.json')))
    assert seen == expected and len(bindings) == len(builds) == 1
    sensitivity = None
    total = 0
    for source in sorted(expected):
        records = rows_by_source[source]
        assert len({r['key'] for r in records}) == len(records)
        counts = collections.Counter(r['row'] for r in records)
        controlled = {k: v for k, v in counts.items() if k.startswith('sensitivity:')}
        assert len(controlled) == 14 and set(controlled.values()) == {1}
        if sensitivity is None:
            sensitivity = set(controlled)
        assert set(controlled) == sensitivity
        assert {k: v for k, v in counts.items() if not k.startswith('sensitivity:')} == EXPECTED
        assert len({r['clean_sha256'] for r in records}) == 1
        originals = {}
        for row in ('R5', 'R6', 'R7'):
            selected = [r for r in records if r['row'] == row]
            originals[row] = {r['sample_id'] for r in selected}
            assert len(originals[row]) == 7
        assert originals['R5'] == originals['R6'] == originals['R7']
        latent = latents_by_source[source]
        assert len({r['key'] for r in latent}) == len(latent)
        assert collections.Counter(r['row'] for r in latent) == LATENTS
        assert all(r['pcm16_bit_identical'] for r in latent if r['row'] == 'R7')
        total += len(records)
    return dict(status='PASS',sources=len(expected),records=total,
        latent_records=sum(map(len,latents_by_source.values())),
        duplicate_source_shards=0,duplicate_record_keys=0,
        missing_records=0,fresh_test_samples=0,r7_hash_mismatches=0,
        new_metric_requests=len(new_requests),duplicate_new_metric_requests=0,
        sealed_cache_copies=sealed_total,imported_cache_copies=imported_total,pending_metric_intents=0,
        metric_binding=next(iter(bindings)),manifest_sha256=digest(manifest_path),
        evidence=evidence,metric_calls=0,group_statistics_computed=0,
        scope='Complete-support record and runtime audit; imported cache copies are not new metric requests')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('manifest')
    p.add_argument('output')
    p.add_argument('folders',nargs='+')
    a=p.parse_args()
    result=audit(a.manifest,a.folders)
    with Path(a.output).open('x') as f:
        json.dump(result,f,indent=2)
    print(json.dumps({k:v for k,v in result.items() if k!='evidence'}))


if __name__=='__main__':
    main()
