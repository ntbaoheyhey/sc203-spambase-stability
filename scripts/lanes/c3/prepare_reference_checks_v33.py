"""Prepare a pinned consumer of the released DEV_FIT four-source references."""
import hashlib
import json
from pathlib import Path
from package_v33 import package


def main():
    root = Path('outputs/lanes/c3')
    latent_job = root / 'jobs/c3-v33-latent-fit4-r1'
    stage_job = root / 'jobs/c3-v33-stage-fit4-r1'
    latent_result = latent_job / 'collected/c3-v33-latents/result.json'
    stage_result = stage_job / 'collected/c3-v33-waveforms/result.json'
    latent = json.loads(latent_result.read_text())
    stage = json.loads(stage_result.read_text())
    assert latent['status'] == stage['status'] == 'COMPLETE'
    assert latent['n_complete'] == stage['n_complete'] == 28
    manifest_path = root / 'splits_v33/DEV_FIT_rows.jsonl'
    membership = {item['row_id']: item for item in map(json.loads, manifest_path.read_text().splitlines())}
    inputs = [str(latent_result), str(stage_result), str(manifest_path),
              'scripts/lanes/c3/prepare_reference_checks_v33.py', 'scripts/lanes/c3/package_v33.py']
    items = []
    for row in latent['items']:
        item = membership[row['row_id']]
        stage_record = stage_result.parent / 'items' / row['row_id'] / 'record.json'
        latent_record = latent_result.parent / 'items' / row['row_id'] / 'record.json'
        assert hashlib.sha256(latent_record.read_bytes()).hexdigest() == row['record_sha256']
        items.append(dict(item, reference_record=dict(path='c3-v33-waveforms/items/'+row['row_id']+'/record.json',
                         sha256=hashlib.sha256(stage_record.read_bytes()).hexdigest()),
                         latent_record=dict(path='c3-v33-latents/items/'+row['row_id']+'/record.json',
                         sha256=row['record_sha256'])))
        inputs.extend([str(stage_record), str(latent_record)])
    names = ['reference_check_worker.py', 'devfit_score_worker.py', 'scorer_v33.py', 'manifest_v33.py',
             'c1_runtime.py', 'c1_sources.json', 'c1_metric_pins.json', 'sonicmaster_types.py', 'msr.py', 'lsd.py',
             'vendor/msrkit/calculate_metrics.py']
    paths = [Path('src/lanes/c3/eval') / name for name in names]
    paths.extend(map(Path, ['src/lanes/c3/latent/transport.py',
        'src/lanes/c3/vendor/sonicmaster/evaluation/evaluate_control_multiple_degs_mass.py']))
    spec = dict(split_lock_sha256=latent['split_lock_sha256'], contract_sha256=latent['contract_sha256'],
                items=items, membership=[membership[item['row_id']] for item in items])
    package('c3-v33-reference-check-r1', 'vanthinhh', {str(path): path.read_text() for path in paths},
            spec, inputs, entrypoint='src.lanes.c3.eval.reference_check_worker', task='D.3',
            result_root='c3-v33-reference-check', kernels=[
                json.loads((job / 'manifest.json').read_text())['kernel_ref'] for job in [latent_job, stage_job]],
            datasets=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])


if __name__ == '__main__':
    main()
