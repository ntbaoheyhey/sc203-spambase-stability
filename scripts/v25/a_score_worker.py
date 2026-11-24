"""Pinned singleton CPU metrics for frozen Phase A outputs, with source identity."""
import csv
from dataclasses import dataclass
import json
from pathlib import Path
import tempfile
import time


def main(spec):
    assert Path('/kaggle/input').exists(), 'Kaggle-only scientific computation'
    import numpy as np
    import soundfile as sf
    import torch
    from metric_runtime import Metrics, FRAMES, sha
    import ablation_metrics
    from runlog import append_run, FIELDS
    torch.set_num_threads(2)
    start = time.monotonic()
    out = Path('a-score'); out.mkdir()
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    stages = [p for p in Path('/kaggle/input').rglob('a-stage/result.json') if sha(p) == spec['stage_sha256']]
    parents = [p for p in Path('/kaggle/input').rglob('a-inference/result.json') if sha(p) == spec['inference_sha256']]
    assert len(stages) == len(parents) == 1
    stage = json.loads(stages[0].read_text()); parent = json.loads(parents[0].read_text())
    assert stage['cohort_sha256'] == parent['cohort_sha256'] == spec['cohort_sha256']
    assert parent['matrix_sha256'] == spec['matrix_sha256']
    assert parent['status'].startswith('COMPLETE_A_')
    indexed = {r['id']: r for r in stage['rows']}
    assert len(indexed) == 64 and all(r['official_split'] == 'train' for r in indexed.values())
    records = {(r['config_id'], r['item_id']): r for r in parent['rows']}
    assert len(records) == len(parent['rows'])

    def scratch(_root, _request, calc):
        with tempfile.TemporaryDirectory(prefix='visqol-', dir=out) as d:
            return calc(Path(d))
    ablation_metrics.sealed = scratch
    evaluator = Metrics(spec); extra = ablation_metrics.Extras(evaluator, spec)
    assert evaluator.binding == spec['binding']

    @dataclass
    class Config:
        mode: str = 'A_PINNED_CPU_METRICS'
        persistent: bool = True
        two_gpu: bool = False
        vae_fp16: bool = False
        amp: bool = False
        skip_redundant: bool = True
        steps: int = 0
        solver: str = 'none'
        guidance: float = 1.
        seed: int = 0
        vae_mode: str = 'none'
        prompt_mode: str = 'none'
        input_gain: str = 'none'
        clamp: bool = False
        stitch: str = 'none'

    def read(path, digest):
        assert sha(path) == digest
        wave, sr = sf.read(path, dtype='float64', always_2d=True)
        assert sr == 44100 and wave.shape == (1323000, 2) and np.isfinite(wave).all()
        return wave[:FRAMES]

    def scores(wave, reference, path, clean_path, attrs):
        scalar = evaluator.ns['scalar'](wave, reference, attrs)
        assert np.isfinite(scalar['ssim']) and np.isfinite(scalar['kl_x1000'])
        # Attributes may be undefined for an individual signal; never replace them with zero.
        clean_scalar = {k: float(v) if v is not None and np.isfinite(v) else None for k, v in scalar.items()}
        pq = float(evaluator.pq.forward([dict(path=str(path))])[0]['PQ'])
        clap = evaluator.clap(wave)
        vq = extra.visqol(path, clean_path)
        assert np.isfinite(pq) and np.isfinite(clap).all() and np.isfinite(vq['value'])
        return dict(**clean_scalar, pq=pq, clap=clap, visqol=vq,
                    rms=float(np.sqrt(np.mean(wave * wave))))

    clean_cache = {}; input_cache = {}; output_rows = []
    for pos, entry in enumerate(spec['entries']):
        begin = time.monotonic()
        row = records[(entry.get('inference_config_id',entry['config_id']), entry['item_id'])]; item = indexed[row['item_id']]
        assert row['source_id'] == item['source_id'] and row['sha256'] == entry['sha256']
        assert row['params'] == entry['params']
        c = read(stages[0].parent / item['C_file'], item['C_sha256'])
        x = read(stages[0].parent / item['X_file'], item['X_sha256'])
        s = read(parents[0].parent / row['file'], row['sha256'])
        with tempfile.TemporaryDirectory(prefix='common-support-', dir=out) as d:
            paths = {arm: Path(d) / (arm + '.wav') for arm in ['C', 'X', 'S']}
            for arm, wave in [('C', c), ('X', x), ('S', s)]:
                sf.write(paths[arm], wave, 44100, subtype='FLOAT')
            value = scores(s, c, paths['S'], paths['C'], item['specifics'])
            primary_wall = time.monotonic() - begin
            if pos == 0:
                repeat_begin = time.monotonic()
                repeat = scores(s, c, paths['S'], paths['C'], item['specifics'])
                diffs = {key: abs(value[key] - repeat[key]) for key in ['ssim', 'kl_x1000', 'pq']}
                diffs['visqol'] = abs(value['visqol']['value'] - repeat['visqol']['value'])
                diffs['clap_maxabs'] = float(np.max(np.abs(np.array(value['clap']) - repeat['clap'])))
                assert all(v <= (1e-4 if k == 'pq' else 1e-6) for k, v in diffs.items())
                (out / 'repeat_fixture.json').write_text(json.dumps(dict(status='PASS', differences=diffs,
                    independent_forwards=True, common_frames=FRAMES, metric_binding=evaluator.binding), indent=2) + '\n')
                append_run(out / 'RUN_REGISTRY.csv', spec, Config(), dict(id='repeat:' + row['item_id'],
                    source_id=row['source_id'], official_split='train'), time.monotonic() - repeat_begin,
                    dict(operation='A_evaluator_repeat_fixture', metric_binding=evaluator.binding))
            sid = item['source_id']
            if sid not in clean_cache:
                tick = time.monotonic()
                clean_cache[sid] = scores(c, c, paths['C'], paths['C'], item['specifics'])
                append_run(out / 'RUN_REGISTRY.csv', spec, Config(), dict(id='C:' + item['id'],
                    source_id=sid, official_split='train'), time.monotonic() - tick,
                    dict(operation='A_C_control', metric_binding=evaluator.binding))
                tick = time.monotonic()
                input_cache[sid] = scores(x, c, paths['X'], paths['C'], item['specifics'])
                append_run(out / 'RUN_REGISTRY.csv', spec, Config(), dict(id='X:' + item['id'],
                    source_id=sid, official_split='train'), time.monotonic() - tick,
                    dict(operation='A_X_control', metric_binding=evaluator.binding))
        result = dict(config_id=entry['config_id'], inference_config_id=row['config_id'], params=row['params'], item_id=item['id'], source_id=sid,
            vocal_class=item['vocal_class'], group=item['group'], attributes=item['specifics'],
            scores=value, clean=clean_cache[sid], input=input_cache[sid], audio_sha256=row['sha256'],
            clean_sha256=item['C_sha256'], input_sha256=item['X_sha256'], common_frames=FRAMES,
            trim_frames=2040, metric_binding=evaluator.binding, official_split='train',
            labels_produced=0, fad_status='SET_LEVEL_ONLY_FROM_SAVED_CLAP', inference_record=row['record'])
        output_rows.append(result)
        with (out / 'per_item.jsonl').open('a') as f:
            f.write(json.dumps(result, allow_nan=False) + '\n')
        append_run(out / 'RUN_REGISTRY.csv', spec, Config(), dict(id=entry['config_id'] + ':' + item['id'],
            source_id=sid, official_split='train'), primary_wall,
            dict(operation='A_pinned_CPU_metrics', params=row['params'], audio_sha256=row['sha256'],
                 common_frames=FRAMES, metric_binding=evaluator.binding, scoring_gpu_h=0))
        print('A_SCORED', row['config_id'], item['id'], pos + 1, len(spec['entries']), flush=True)
    with (out / 'RUN_REGISTRY.csv').open() as f:
        registry = list(csv.DictReader(f))
    for r in registry:
        r['gpu_h'] = '0'; r['metrics_ref'] = spec['kernel_ref'] + '/a-score/per_item.jsonl'
    with (out / 'RUN_REGISTRY.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS); writer.writeheader(); writer.writerows(registry)
    result = dict(status='COMPLETE_A_SCORE', n_rows=len(output_rows), n_sources=len(clean_cache),
        wall_s=time.monotonic() - start, gpu_h=0, cohort_sha256=spec['cohort_sha256'],
        matrix_sha256=spec['matrix_sha256'], metric_binding=evaluator.binding, official_split='train',
        fresh_test_accessed=False, labels_produced=0, per_item_sha256=sha(out / 'per_item.jsonl'))
    (out / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
