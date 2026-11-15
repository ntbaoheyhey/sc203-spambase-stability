"""Post-hoc mechanism measurements on saved TRAIN outputs; Kaggle only."""
import csv
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def energy(wave):
    import numpy as np
    return float(np.sqrt(np.mean(wave * wave)))


def paired_summary(values):
    import numpy as np
    a = np.asarray(values, dtype=np.float64)
    assert a.shape == (24,) and np.isfinite(a).all()
    indices = np.random.default_rng(20261117).integers(24, size=(10000, 24))
    return dict(mean=float(a.mean()), ci95=np.quantile(a[indices].mean(1), [.025, .975]).tolist())


def main(spec):
    assert Path('/kaggle/input').exists(), 'Kaggle-only diagnostic'
    import numpy as np
    import soundfile as sf
    from scipy.ndimage import uniform_filter1d as smooth
    from method_v25i_worker import spectral, PARAMS
    from runlog import append_run, FIELDS
    from threadpoolctl import threadpool_limits
    start = time.monotonic(); out = Path('method-diagnostic'); out.mkdir()
    def write(name, value):
        (out / name).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    assert spec['params'] == PARAMS
    # Known-answer checks concern this measurement, never rerender a method.
    assert energy(np.zeros((32, 2))) == 0
    assert energy(np.ones((32, 2))) == 1
    assert paired_summary([-1.] * 24) == dict(mean=-1., ci95=[-1., -1.])
    assert paired_summary([0.] * 24) == dict(mean=0., ci95=[0., 0.])
    write('fixtures.json', dict(status='PASS', rms_identity=True, bootstrap_sign=True))
    dev = spec['dev']; assert len(dev) == len({r['source_id'] for r in dev}) == 24
    assert all(r['official_split'] == 'train' for r in dev)
    baseline = {}; roots = {}
    for pin in spec['baseline_pins']:
        hits = [p for p in Path('/kaggle/input').rglob('fgd-baseline-scored/result.json') if sha(p) == pin['sha256']]
        assert len(hits) == 1
        p = hits[0]; lock = p.parent / 'run-lock.json'
        assert sha(lock) == pin['run_lock_sha256']
        assert json.loads(lock.read_text())['metric_binding'] == spec['binding']
        for row in json.loads(p.read_text())['rows']:
            assert row['official_split'] == 'train'
            assert row['manifest_sha256'] == spec['manifest_sha256']
            assert row['sample_id'] not in baseline
            baseline[row['sample_id']] = row; roots[row['sample_id']] = p.parent
    methods = {}; output_roots = {}
    for pin in spec['method_pins']:
        hits = [p for p in Path('/kaggle/input').rglob('method-pilot/result.json') if sha(p) == pin['result_sha256']]
        assert len(hits) == 1
        p = hits[0]; result = json.loads(p.read_text()); table = p.parent / 'per_item.jsonl'
        assert result['method'] == pin['method'] and result['status'] == 'COMPLETE_METHOD_PILOT'
        assert result['split_sha256'] == spec['split_sha256'] and not result['fresh_test_accessed']
        assert sha(table) == pin['table_sha256'] == result['per_item_sha256']
        rows = [json.loads(line) for line in table.read_text().splitlines()]
        assert len(rows) == 24
        methods[pin['method']] = {r['sample_id']: r for r in rows}; output_roots[pin['method']] = p.parent
    assert set(methods) == {'M02', 'M03'}
    def read(path, digest):
        assert sha(path) == digest
        wave, sr = sf.read(path, dtype='float64', always_2d=True)
        assert sr == 44100 and wave.shape == (1320960, 2) and np.isfinite(wave).all()
        return wave
    cfg = SimpleNamespace(mode='POSTHOC_MECHANISM', persistent=False, two_gpu=False,
        vae_fp16=False, amp=False, skip_redundant=True, steps=0, solver='none',
        guidance=1., seed=20261117, vae_mode='none', prompt_mode='none', input_gain='none', clamp=False, stitch='none')
    records = []
    with threadpool_limits(limits=2):
        for item in dev:
            tick = time.monotonic(); sid = item['source_id']; iid = item['id']; row = baseline[iid]
            assert row['source_id'] == sid and row['attributes'] == item['specifics']
            x, v, s = [read(roots[iid] / iid / (a + '.wav'), row['audio_hashes'][a]) for a in ['input', 'vae', 'sonicmaster']]
            denom = energy(s); assert denom > 1e-12
            relative = {}; pins = {'S': row['audio_hashes']['sonicmaster']}
            for method in ['M02', 'M03']:
                measured = methods[method][iid]
                assert measured['source_id'] == sid
                assert measured['audio_hashes']['sonicmaster'] == row['audio_hashes']['sonicmaster']
                digest = measured['audio_hashes'][method]
                y = read(output_roots[method] / (iid + '-' + method + '.wav'), digest)
                relative[method] = energy(y - s) / denom; pins[method] = digest
            xx, vv, ss = map(spectral, (x, v, s)); residual = xx - vv; edit = ss - vv
            cross = smooth((xx * vv.conj()).real, 9, axis=-1) + 1j * smooth((xx * vv.conj()).imag, 9, axis=-1)
            coherence = np.abs(cross)**2 / (smooth(abs(xx)**2, 9, axis=-1) * smooth(abs(vv)**2, 9, axis=-1) + 1e-12)
            coherence_gate = np.clip((coherence - .8) / .2, 0, 1)
            veto = 1 / (1 + (abs(edit) / (.5 * (abs(vv) + 1e-6)))**2)
            gate = coherence_gate * veto
            power = abs(residual)**2; total = float(power.sum()); assert total > 0
            value = dict(source_id=sid, sample_id=iid, relative_intervention_rms=relative,
                raw_residual_relative_rms=energy(x-v)/denom, restoration_edit_relative_rms=energy(s-v)/denom,
                coherence_gate_mean=float(coherence_gate.mean()), edit_veto_mean=float(veto.mean()),
                joint_gate_mean=float(gate.mean()), joint_gate_nonzero_fraction=float((gate > 0).mean()),
                coherence_residual_energy_fraction=float(np.sum(power*coherence_gate**2)/total),
                joint_residual_energy_fraction=float(np.sum(power*gate**2)/total), audio_hashes=pins)
            records.append(value)
            with (out/'per_source.jsonl').open('a') as stream:
                stream.write(json.dumps(value, allow_nan=False)+'\n')
            append_run(out/'RUN_REGISTRY.csv', spec, cfg, dict(id=iid, official_split='train'),
                time.monotonic()-tick, dict(operation='posthoc_saved_output_diagnostic', methods=['M02','M03'],
                    new_audio=0, quality_scoring_calls=0, split_sha256=spec['split_sha256']))
            print('DIAGNOSTIC_SOURCE', sid, len(records), flush=True)
    delta = paired_summary([r['relative_intervention_rms']['M02']-r['relative_intervention_rms']['M03'] for r in records])
    summaries = {m: paired_summary([r['relative_intervention_rms'][m] for r in records]) for m in ['M02','M03']}
    with (out/'RUN_REGISTRY.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        row['gpu_h']='0'; row['metrics_ref']=spec['kernel_ref']+'/method-diagnostic/result.json'
    with (out/'RUN_REGISTRY.csv').open('w', newline='') as stream:
        writer=csv.DictWriter(stream, fieldnames=FIELDS); writer.writeheader(); writer.writerows(rows)
    write('result.json', dict(status='COMPLETE_POSTHOC_METHOD_DIAGNOSTIC', n_sources=24,
        prediction='M02 intervention RMS lower than M03', prediction_supported=delta['ci95'][1]<0,
        relative_intervention_rms=summaries, paired_M02_minus_M03=delta, wall_s=time.monotonic()-start,
        gpu_h=0, new_audio=0, quality_scoring_calls=0, exploratory=True, fresh_test_accessed=False,
        reserve_accessed=False, split_sha256=spec['split_sha256'], bootstrap_draws=10000, seed=20261117,
        limitation='Post-hoc association, no causal attribution or rescue of primary verdicts; PCM16 quantization and clamp included in saved-output delta.',
        evidence={p.name:sha(p) for p in out.iterdir() if p.is_file()}))
