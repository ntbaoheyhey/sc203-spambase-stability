"""Use certified sparse seals for every already-collected serial predecessor."""
from pathlib import Path


def validate_certificate(spec):
    from sonic_panel.fgd_contracts import pinned_json, sha256_file
    proof = pinned_json(spec['sparse_certificate'])
    owners = spec['prior_blend_owners']
    identities = [owner['collection']['path'] for owner in owners]
    if (proof['status'] != 'PASS_PINNED_SPARSE_BLEND_PREDECESSOR'
            or proof['account'] != spec['account'] or proof['tests'] != 12
            or proof['source_hashes'] != spec['sparse_source_hashes']
            or not owners or len(identities) != len(set(identities))
            or proof['original_sparse_owner'] != owners[0]
            or any(proof[key] != 0 for key in ('model_calls', 'metric_calls', 'new_metric_requests', 'training_steps', 'gpu_hours'))):
        raise ValueError('Original sparse transport certificate or predecessor identity differs')
    for name, digest in spec['sparse_source_hashes'].items():
        if sha256_file(name) != digest:
            raise ValueError('Certified sparse seal transport changed')
    # The unchanged scientific worker independently checks the entire ordered
    # predecessor list, all collection bytes, recursive seals, and source scope.
    return proof


def main(spec, session_started):
    from sonic_panel.fgd_contracts import sha256_file
    if Path('STOP').exists():
        raise RuntimeError('Root STOP')
    for name, digest in spec['serial_entry_source_hashes'].items():
        if sha256_file(name) != digest:
            raise ValueError('Serial-owner entry changed')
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
