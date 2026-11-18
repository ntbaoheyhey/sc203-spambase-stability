"""Preregistered TRAIN24 screens. All numerical execution stays on Kaggle."""
import hashlib
import json
import multiprocessing as mp
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import time


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def mounted(pattern, digest):
    matches = [p for p in Path('/kaggle/input').rglob(pattern) if sha(p) == digest]
    assert len(matches) == 1, (pattern, 'Need exact same-owner mount')
    return matches[0]


def distance(a, b):
    import numpy as np
    a, b = a.astype(np.float64), b.astype(np.float64)
    ea, eb = np.mean(a*a), np.mean(b*b)
    if ea < 1e-10 and eb < 1e-10:
        return None
    return float(np.sqrt(np.mean((a-b)**2)/(.5*(ea+eb)+1e-12)))


def worker(rank, spec, stage_root, stage_rows):
    os.environ['CUDA_VISIBLE_DEVICES'] = str(rank)
    import importlib.metadata as md
    import numpy as np
    import soundfile as sf
    import torch
    from separator_adapters import Separator, N, SR
    out = Path('v29-train-screen')
    assets = {a['model']: str(Path(stage_root) / a['path']) for a in spec['assets'] if a['kind']=='checkpoint'}
    tick = time.perf_counter()
    separator = Separator(spec['separator'], assets, Path.cwd())
    torch.cuda.synchronize()
    environment = dict(settings=separator.settings, model_load_s=time.perf_counter()-tick,
        gpu=torch.cuda.get_device_name(0), packages={p:md.version(p) for p in
        ['torch', 'numpy', 'soundfile', 'demucs', 'einops', 'librosa', 'accelerate',
         'beartype', 'rotary-embedding-torch']}, source_hashes=spec['source_hashes'])
    dump(out / f'environment-{rank}.json', environment)
    records = []
    for item in stage_rows[rank::2]:
        inputs = {}
        for label in ('C', 'X'):
            path = Path(stage_root) / item[label+'_file']
            assert sha(path) == item[label+'_sha256']
            audio, sr = sf.read(path, dtype='float32', always_2d=True)
            assert sr == SR and audio.shape == (1323000, 2) and np.isfinite(audio).all()
            inputs[label] = np.ascontiguousarray(audio[:N].T)
        inputs['H'] = inputs['C'] + np.float32(.5)*(inputs['X']-inputs['C'])
        inputs['C_gain'] = np.float32(.5)*inputs['C']
        inputs['C_shift'] = np.pad(inputs['C'], ((0, 0), (4410, 0)))
        outputs, operations, pins = {}, [], {}
        folder = out / 'stems' / item['id']; folder.mkdir(parents=True)
        for label in ('C', 'X', 'H', 'C_gain', 'C_shift'):
            wave = inputs[label]
            torch.cuda.synchronize(); torch.cuda.reset_peak_memory_stats()
            tick = time.perf_counter()
            stems = separator(wave)
            torch.cuda.synchronize()
            elapsed = time.perf_counter()-tick
            peak = torch.cuda.max_memory_allocated()
            input_sha = hashlib.sha256(np.ascontiguousarray(wave, dtype='<f4').tobytes()).hexdigest()
            if label == 'C_shift': stems = stems[:, :, 4410:4410+N]
            assert stems.shape == (2, 2, N) and np.isfinite(stems).all()
            outputs[label] = stems
            pins[label] = {}
            for index, stem in enumerate(('vocal', 'accompaniment')):
                path = folder / (label+'-'+stem+'.wav')
                sf.write(path, stems[index].T, SR, subtype='FLOAT')
                pins[label][stem] = dict(path=str(path.relative_to(out)), sha256=sha(path), frames=N)
            operations.append(dict(label=label, input_frames=wave.shape[-1],
                input_array_sha256=input_sha, wall_s=elapsed, peak_allocated_bytes=peak,
                output_frames=N, shift_crop=4410 if label=='C_shift' else 0))
        vocal = outputs['C'][0]
        gain = distance(outputs['C_gain'][0]/np.float32(.5), vocal)
        shift = distance(outputs['C_shift'][0], vocal)
        ladder_h = distance(outputs['H'][0], vocal)
        ladder_x = distance(outputs['X'][0], vocal)
        native = spec['separator'] != 'melband_kj'
        def energy(w): return float(np.mean(w.astype(np.float64)**2))
        def leakage(label):
            return float(10*np.log10((energy(outputs[label][0])+1e-12)/(energy(inputs[label])+1e-12)))
        row = dict(source_id=item['source_id'], item_id=item['id'], group=item['group'],
            vocal_class=item['vocal_class'], official_split='train', support_frames=N,
            source_input_hashes={label:item[label+'_sha256'] for label in ('C', 'X')},
            outputs=pins, operations=operations, reference_vocal_rms=energy(vocal)**.5,
            native_resum_d=distance(outputs['C'].sum(0), inputs['C']) if native else None,
            native_resum_status='MEASURED_NATIVE' if native else 'NOT_APPLICABLE_IDENTITY',
            gain_d=gain, shift_d=shift, consistency_max=max(gain, shift) if gain is not None and shift is not None else None,
            ladder_h_d=ladder_h, ladder_x_d=ladder_x,
            monotonic=ladder_h <= ladder_x+.02 if ladder_h is not None and ladder_x is not None else None,
            leakage_c_db=leakage('C'), leakage_x_db=leakage('X'))
        dump(out / (item['id']+'-record.json'), row)
        records.append(row)
        print('V29_TRAIN_SCREENED', spec['separator'], rank, item['source_id'], len(records), flush=True)
    dump(out / f'worker-{rank}.json', dict(rows=records, environment=environment))


def screen(rows, separator, environments):
    import numpy as np
    vocal = [r for r in rows if r['vocal_class']=='vocal']
    no_vocal = [r for r in rows if r['vocal_class']=='no_vocal']
    assert len(rows)==24 and len(vocal)==len(no_vocal)==12
    assert all(r['official_split']=='train' and len(r['operations'])==5 for r in rows)
    native = separator != 'melband_kj'
    resum = [r['native_resum_d'] for r in rows]
    consistency = [r['consistency_max'] for r in vocal]
    coverage = all(v is not None for v in consistency) and all(r['reference_vocal_rms']>=1e-5 for r in vocal)
    coverage = coverage and all(r['monotonic'] is not None for r in vocal)
    if native: coverage = coverage and all(v is not None for v in resum)
    median = lambda values: float(np.median(values))
    quantile = lambda values, q: float(np.percentile(values, q, method='linear'))
    stats = dict(native_resum_median=median(resum) if native and None not in resum else None,
        native_resum_max=max(resum) if native and None not in resum else None,
        consistency_median=median(consistency) if None not in consistency else None,
        consistency_p95=quantile(consistency, 95) if None not in consistency else None,
        leakage_c_median_db=median([r['leakage_c_db'] for r in no_vocal]),
        leakage_c_p90_db=quantile([r['leakage_c_db'] for r in no_vocal], 90),
        monotonic_vocal_count=sum(r['monotonic'] is True for r in vocal),
        inference_median_s=median([o['wall_s'] for r in rows for o in r['operations']]),
        peak_allocated_bytes=max(o['peak_allocated_bytes'] for r in rows for o in r['operations']),
        gpu_names=sorted({e['gpu'] for e in environments}))
    gates = dict(coverage=coverage,
        native_resum=not native or (stats['native_resum_median'] is not None and
            stats['native_resum_median']<=.10 and stats['native_resum_max']<=.30),
        consistency=coverage and stats['consistency_median']<=.10 and stats['consistency_p95']<=.30,
        no_vocal_leakage=stats['leakage_c_median_db']<=-20 and stats['leakage_c_p90_db']<=-10,
        monotonicity=stats['monotonic_vocal_count']>=9,
        cost=stats['inference_median_s']<=120 and stats['peak_allocated_bytes']<=14*1024**3,
        hardware=len(stats['gpu_names'])==1 and stats['gpu_names'][0] in ('Tesla T4', 'Tesla P100-PCIE-16GB'))
    passed = all(gates.values())
    return dict(passed=passed, gates=gates, failed_gates=[k for k,v in gates.items() if not v],
        statistics=stats, calibration_f_s=stats['consistency_p95'] if passed else None,
        calibration_definition='linear percentile95 of max inverse-gain/shift d on locked vocal TRAIN12')


def main(spec):
    assert Path('/kaggle/input').exists(), 'No local numerical execution'
    started = time.perf_counter()
    for name, digest in spec['source_hashes'].items(): assert sha(name)==digest
    stage_path = mounted('v29-train-stage/result.json', spec['stage_sha256'])
    stage = json.loads(stage_path.read_text())
    assert stage['status']=='COMPLETE_V29_TRAIN_STAGING' and stage['cohort_sha256']==spec['cohort_sha256']
    assert stage['source_ids']==spec['source_ids'] and stage['n_sources']==24
    assert stage['new_test_accessed'] is False and all(r['official_split']=='train' for r in stage['rows'])
    assert stage['assets']==spec['assets']
    for pin in spec['assets']: assert sha(stage_path.parent/pin['path'])==pin['sha256']
    runtime_root = mounted('k0-stage/result.json', spec['runtime_sha256']).parent
    for pin in spec['wheels']['files']: assert sha(runtime_root/'wheels'/pin['filename'])==pin['sha256']
    os.environ['PIP_NO_INDEX']='1'; os.environ['PIP_FIND_LINKS']=str(runtime_root/'wheels')
    from kaggle_runtime import configure
    configure()
    out=Path('v29-train-screen'); out.mkdir(exist_ok=False)
    wheel_dir=out/'wheels'; wheel_dir.mkdir()
    archive=mounted('analysis-wheels.bin', spec['analysis_wheels']['archive_sha256'])
    with tarfile.open(archive) as tar:
        assert all(m.isfile() and Path(m.name).name==m.name for m in tar.getmembers())
        tar.extractall(wheel_dir, filter='data')
    wheels=[]
    for pin in spec['analysis_wheels']['files']:
        path=wheel_dir/pin['filename']; assert sha(path)==pin['sha256']; wheels.append(str(path))
    wheels.extend(str(stage_path.parent/p['path']) for p in spec['assets'] if p['kind']=='wheel')
    subprocess.run([sys.executable,'-m','pip','install','-q','--no-index','--no-deps',*wheels], check=True)
    os.environ['TORCH_HOME']='/kaggle/working/v29-demucs'
    cache=Path(os.environ['TORCH_HOME'])/'hub/checkpoints'; cache.mkdir(parents=True)
    for pin in spec['demucs_checkpoints']:
        source=mounted(pin['file'], pin['sha256']); shutil.copyfile(source, cache/pin['file'])
    import torch
    assert torch.cuda.device_count()==2, 'Pinned dual T4 session required'
    ctx=mp.get_context('spawn')
    processes=[ctx.Process(target=worker,args=(rank,spec,str(stage_path.parent),stage['rows'])) for rank in range(2)]
    for process in processes: process.start()
    for process in processes: process.join()
    assert all(p.exitcode==0 for p in processes), 'Keep partial outputs; inspect before bounded remedy'
    workers=[json.loads((out/f'worker-{rank}.json').read_text()) for rank in range(2)]
    by_id={r['source_id']:r for w in workers for r in w['rows']}
    assert len(by_id)==24 and set(by_id)==set(spec['source_ids'])
    rows=[by_id[sid] for sid in spec['source_ids']]
    decision=screen(rows,spec['separator'],[w['environment'] for w in workers])
    dump(out/'result.json',dict(status='COMPLETE_V29_TRAIN_SCREEN',separator=spec['separator'],
        n_sources=24,source_ids=spec['source_ids'],cohort_sha256=spec['cohort_sha256'],
        stage_sha256=spec['stage_sha256'],prereg_sha256=spec['prereg_sha256'],
        source_hashes=spec['source_hashes'],rows=rows,screen=decision,
        new_test_compute=False,official_split='train',seed=20261118,
        wall_s=time.perf_counter()-started,selected_for_test=False))


if __name__=='__main__':
    raise RuntimeError('Use committed package specification')
