"""Analyze completed Phase A configurations on Kaggle, without selecting winners."""
import csv
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_complete(spec):
    assert Path('/kaggle/input').exists(), 'Kaggle-only score metadata loading'
    from a_chunk_stats import validate_rows
    from a_score_identity import verified_rows
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    cohort = spec['cohort']; matrix = spec['matrix']; rows = []
    expected = {r['id']: r for r in cohort['rows']}
    assert len(expected) == 64 and all(r['official_split'] == 'train' for r in expected.values())
    for pin in spec['score_pins']:
        hits = [p for p in Path('/kaggle/input').rglob(pin.get('result_filename','a-score/result.json')) if sha(p) == pin['result_sha256']]
        assert len(hits) == 1
        path = hits[0]; result = json.loads(path.read_text()); table = path.parent / pin.get('table_filename','per_item.jsonl')
        assert result['status'] == 'COMPLETE_A_SCORE' and result['official_split'] == 'train'
        assert not result['fresh_test_accessed']
        assert result['cohort_sha256'] == spec['cohort_sha256']
        assert result['matrix_sha256'] == spec['matrix_sha256']
        assert result['metric_binding'] == spec['binding']
        assert sha(table) == result['per_item_sha256'] == pin['table_sha256']
        current = [json.loads(line) for line in table.read_text().splitlines()]
        assert len(current) == result['n_rows'] == len(pin['entries'])
        rows.extend(verified_rows(current,pin['entries'],expected,pin.get('aliases',[])))
    complete, incomplete = validate_rows(rows, matrix, cohort['source_ids'], spec['binding'])
    return complete, incomplete


def main(spec):
    assert Path('/kaggle/input').exists(), 'Kaggle-only statistics'
    from a_chunk_stats import summarize
    from runlog import append_run, FIELDS
    from threadpoolctl import threadpool_limits
    start = time.monotonic(); out = Path('a-analysis'); out.mkdir()
    complete, incomplete = load_complete(spec)
    requested=spec.get('analysis_configs',sorted(complete))
    assert requested and len(requested)==len(set(requested))
    assert set(requested)<=set(complete), 'Requested analysis configuration lacks complete source coverage'
    fad_engine=spec.get('fad_engine','thin_svd')
    matrix = spec['matrix']
    config_map = {r['id']: r for r in matrix['configs']}
    cfg = SimpleNamespace(mode='A_DESCRIPTIVE_ANALYSIS', persistent=False, two_gpu=False,
        vae_fp16=False, amp=False, skip_redundant=True, steps=0, solver='none', guidance=1.,
        seed=20261118, vae_mode='none', prompt_mode='none', input_gain='none', clamp=False, stitch='none')
    with threadpool_limits(limits=2):
        for cid in sorted(requested):
            records=complete[cid]
            tick = time.monotonic()
            summary = summarize(records, complete.get('O00'), fad_engine=fad_engine)
            summary['config'] = config_map[cid]
            (out / (cid + '.json')).write_text(json.dumps(summary, indent=2, allow_nan=False) + '\n')
            append_run(out / 'RUN_REGISTRY.csv', spec, cfg, dict(id=cid, official_split='train'),
                time.monotonic() - tick, dict(operation='A_descriptive_chunk_analysis', params=config_map[cid]['params'],
                    n_sources=64, scalar_draws=10000, fad_draws=2000, fad_engine=fad_engine,
                    selection=False, metric_binding=spec['binding']))
            print('A_ANALYZED', cid, flush=True)
    with (out / 'RUN_REGISTRY.csv').open() as f:
        records = list(csv.DictReader(f))
    for row in records:
        row['gpu_h'] = '0'; row['metrics_ref'] = spec['kernel_ref'] + '/a-analysis/'
    with (out / 'RUN_REGISTRY.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS); writer.writeheader(); writer.writerows(records)
    result = dict(status='COMPLETE_A_CHUNK_ANALYSIS', complete_configs=sorted(requested),
        fad_engine=fad_engine, accelerated_fad_used=fad_engine=='thin_svd',
        incomplete_configs=incomplete, reference_available='O00' in complete,
        missing_configs=sorted(set(config_map) - set(requested)), available_configs=sorted(complete),
        wall_s=time.monotonic() - start,
        gpu_h=0, metric_binding=spec['binding'], cohort_sha256=spec['cohort_sha256'],
        matrix_sha256=spec['matrix_sha256'], official_split='train', fresh_test_accessed=False,
        hypothesis_verdicts='PENDING_FULL_COVERAGE_AND_VALIDATED_DETECTORS', selection=False,
        score_inputs=[dict(result_sha256=p['result_sha256'],table_sha256=p['table_sha256'],
                           aliases=p.get('aliases',[])) for p in spec['score_pins']],
        fanova_status='NOT_COMPUTED; separate full-40-joint analysis required',
        evidence={p.name: sha(p) for p in out.iterdir() if p.is_file()})
    (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
