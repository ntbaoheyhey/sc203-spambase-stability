"""Validate existing parity evidence; never run metrics or recompute differences."""
import hashlib
import json
from pathlib import Path
from prepare_ear_pair import verified


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def proof_arguments(parser, required=True):
    group = parser.add_mutually_exclusive_group(required=required)
    group.add_argument('--parity-job', help='Existing hash-verified exact PASS job')
    group.add_argument('--ruling', help='Hash-bound reviewer PASS_NUMERICAL receipt')


def accepted_parity(parity_job=None, ruling_path=None):
    assert bool(parity_job) != bool(ruling_path), 'Choose exactly one parity authority'
    if ruling_path:
        proof = Path(ruling_path)
        ruling = json.loads(proof.read_text())
        assert ruling['schema'] == 'sc203.v28b.decision_parity_ruling.v1'
        assert ruling['status'] == 'PASS_NUMERICAL'
        assert ruling['basis'] == 'reviewer ruling v28b, float32 1-ULP'
        assert ruling['decision_profile_release_allowed'] is True
        assert ruling['scalar_atol'] == 1e-5 and ruling['clap_component_atol'] == 1e-6
        assert ruling['rtol'] == 0 and ruling['non_floating_fields_exact'] is True
        assert ruling['scientific_gate_changes'] == 0
        assert not any(ruling[k] for k in ['new_parity_job', 'new_comparator', 'differences_recomputed'])
        assert ruling['r4_job'] == 'v26-k1plus-decision-parity-r4'
        assert ruling['r4_ref'] == 'aajayagh/sc203-' + ruling['r4_job']
        for prefix in ['r4_verified', 'request', 'binding']:
            assert sha(ruling[prefix+'_path']) == ruling[prefix+'_sha256']
        receipt = json.loads(Path(ruling['r4_verified_path']).read_text())
        assert receipt['all_hashes_match'] and receipt['job'] == ruling['r4_ref']
        assert ruling['r4_outputs'] == receipt['outputs'] and len(ruling['r4_outputs']) == 2
        for pin in ruling['r4_outputs']:
            assert sha(pin['path']) == pin['sha256']
        original, manifest, result = verified(ruling['r4_job'], 'decision-parity/result.json')
        assert any(pin['path'] == str(original) for pin in ruling['r4_outputs'])
        assert result['status'] == 'COMPLETE_DECISION_PROFILE_PARITY_AUDIT'
        assert result['all_pass'] is False and result['tolerance'] == 0
        assert result['tests'] == result['fixture_sources'] == 1
        # These are metadata maxima already computed on Kaggle, not a new comparator.
        summary = result['mismatch_summary']
        assert summary == receipt['mismatch_summary'] == ruling['mismatch_summary']
        assert set(summary) == {'rows:pq', 'embeddings:embedding'}
        assert summary['rows:pq']['count'] == 4
        assert summary['embeddings:embedding']['count'] == 15360
        assert result['mismatch_count'] == 15364
        assert ruling['max_absolute_difference'] == {
            'scalar': summary['rows:pq']['max_absolute_difference'],
            'clap_component': summary['embeddings:embedding']['max_absolute_difference']}
        assert 0 <= ruling['max_absolute_difference']['scalar'] <= ruling['scalar_atol']
        assert 0 <= ruling['max_absolute_difference']['clap_component'] <= ruling['clap_component_atol']
    else:
        proof, manifest, result = verified(parity_job, 'decision-parity/result.json')
        assert result['status'] == 'COMPLETE_DECISION_PROFILE_PARITY' and result['all_pass']
        assert result['tests'] == result['fixture_sources'] == 1 and result['tolerance'] == 0
    for pin in manifest['outputs']:
        assert sha(pin['path']) == pin['sha256']
    binding_path = Path('outputs/v28/provenance/v28a_profile_source_bindings.json')
    binding = json.loads(binding_path.read_text())
    assert binding['region_body_exact']
    assert sha(binding['diff_path']) == binding['diff_sha256']
    assert binding['historical_score_source_hashes'] == result['historical_score_source_hashes']
    worker = sha('scripts/v26/paired_score_worker.py')
    assert binding['decision_worker_sha256'] == result['decision_score_source_hashes']['paired_score_worker.py'] == worker
    return proof, manifest, result
