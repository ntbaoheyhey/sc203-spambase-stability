"""Use the certified sparse predecessor with the unchanged scientific scorer."""
from pathlib import Path


def validate_certificate(spec):
    from sonic_panel.fgd_contracts import pinned_json, sha256_file
    proof = pinned_json(spec['sparse_certificate'])
    if (proof['status'] != 'PASS_PINNED_SPARSE_BLEND_PREDECESSOR'
            or proof['account'] != spec['account'] or proof['tests'] != 12
            or proof['source_hashes'] != spec['sparse_source_hashes']
            or len(spec['prior_blend_owners']) != 1
            or proof['original_sparse_owner'] != spec['prior_blend_owners'][0]
            or any(proof[key] != 0 for key in ('model_calls', 'metric_calls', 'new_metric_requests', 'training_steps', 'gpu_hours'))):
        raise ValueError('Original sparse predecessor certificate differs')
    for name, digest in spec['sparse_source_hashes'].items():
        if sha256_file(name) != digest:
            raise ValueError('Certified sparse seal transport changed')
    return proof


def main(spec, session_started):
    from sonic_panel.fgd_contracts import sha256_file
    if Path('STOP').exists():
        raise RuntimeError('Root STOP')
    for name, digest in spec['second_entry_source_hashes'].items():
        if sha256_file(name) != digest:
            raise ValueError('Second-owner entry changed')
    validate_certificate(spec)
    import sonic_panel.blend_frontier_execution as scorer
    from blend_sparse_cache_v22 import import_verified_cache, verified_cache_root
    from blend_owner_entry_binary_v22 import main as original_entry
    old_import, old_root = scorer.import_verified_cache, scorer.verified_cache_root
    try:
        scorer.import_verified_cache = import_verified_cache
        scorer.verified_cache_root = verified_cache_root
        return original_entry(spec, session_started)
    finally:
        scorer.import_verified_cache, scorer.verified_cache_root = old_import, old_root
