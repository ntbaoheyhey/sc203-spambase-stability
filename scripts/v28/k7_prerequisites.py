"""Bind the completed K1+ scale verdict required by v28a/v28b, metadata only."""
import hashlib
import json
from pathlib import Path
from prepare_ear_pair import verified


def scale_prerequisite():
    path, manifest, result = verified(
        'v26-k1plus-owner-aggregate-r1', 'owner-aggregate/result.json')
    cohort = Path('outputs/v26/cohorts/k1plus_train64.json')
    receipt_path = Path('outputs/v28/provenance/k1plus_scale_verdict_verified.json')
    receipt = json.loads(receipt_path.read_text())
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert result['status'] == 'COMPLETE_K1PLUS_SCALE_VERDICT'
    assert result['n_sources'] == 64
    assert result['cohort_sha256'] == hashlib.sha256(cohort.read_bytes()).hexdigest()
    assert result['source_ids'] == json.loads(cohort.read_text())['source_ids']
    assert result['bootstrap_draws'] == 10000 and result['seed'] == 20261117
    assert receipt['status'] == 'VERIFIED_K1PLUS_SCALE_AGGREGATE'
    assert receipt['result_sha256'] == digest
    assert receipt['decision'] == result['decision']
    assert result['verdict'] in {'WIN', 'NULL', 'KILL', 'INCONCLUSIVE'}
    return [path, receipt_path], dict(ref=manifest['kernel_ref'], sha256=digest,
        status=result['status'], verdict=result['verdict'], n_sources=64)
