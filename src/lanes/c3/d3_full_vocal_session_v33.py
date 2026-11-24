"""D3 resource wrapper; use the unchanged E2 process runner and metric workers."""
import json
from pathlib import Path
import time
from src.lanes.c3.d3_contract_v33 import validate_spec
from src.lanes.c3.full_vocal_session_v33 import physical_gpu_inventory, run_components, sha


def main(spec):
    assert (Path('/') / 'kaggle/input').is_dir(), 'Scientific workers execute on Kaggle only'
    started = time.monotonic()
    validate_spec(spec)
    for path, digest in spec['source_hashes'].items():
        assert sha(path) == digest
    output = Path('c3-v33-full-vocal')
    output.mkdir(exist_ok=False)
    hardware = physical_gpu_inventory()
    (output / 'physical-gpus.json').write_text(json.dumps(hardware, indent=2) + '\n')
    components = run_components(spec, Path.cwd(), output, started) if hardware['status'] == 'PASS' else []
    complete = len(components) == 2 and all(
        c.get('returncode') == 0 and c['result_status'] == 'COMPLETE'
        and c['n_score_rows'] == 42 and not c['timed_out'] for c in components)
    result = dict(
        status='COMPLETE_COMPONENT_RUNS' if complete else 'PARTIAL_CHECKPOINT',
        components=components, physical_gpu_inventory=hardware, expected_rows_per_component=42,
        split_lock_sha256=spec['split_lock_sha256'], request_sha256=spec['request_sha256'],
        source_hashes=spec['source_hashes'], gpu_budget=spec['gpu_budget'],
        component_timeout_seconds=spec['component_timeout_seconds'],
        worker_deadline_seconds=spec['worker_deadline_seconds'],
        worker_deadline_scope='From parent start; server timeout also includes pre-script startup',
        allocation_pin=spec['allocation_pin'], audit_pin=spec['audit_pin'],
        authorization_scope='Exact source/ref approval checked by local C1 admission guard; allocation is not save authority',
        wall_s=time.monotonic()-started, gate_eligible=False, score_join_applied=False,
        numerical_sources_unchanged=True, full_certification=False, billed_gpu_hours=None)
    (output / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
