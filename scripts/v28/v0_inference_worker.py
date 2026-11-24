"""Frozen HTDemucs/Oobleck diagnostic. Waveforms and models stay on Kaggle."""
import csv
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
import uuid
from datetime import datetime, timezone
from v0_contract import ARMS, BRANCHES, N, SR


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def worker(rank, spec, stage_root, runtime_root, items):
    os.environ['CUDA_VISIBLE_DEVICES'] = str(rank)
    import numpy as np
    import soundfile as sf
    import torch
    from demucs.apply import apply_model
    from diffusers import AutoencoderOobleck
    from stems import StemCache, SETTINGS
    from runlog import FIELDS

    torch.set_num_threads(2)
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
    out = Path('v0-inference')
    load_started = time.perf_counter()
    separator = StemCache(out / f'separator-cache-{rank}', device='cuda:0')
    assert SETTINGS == spec['separator_settings']
    assert separator.checkpoints == spec['demucs_checkpoints']
    vae = AutoencoderOobleck.from_pretrained(str(Path(runtime_root) / 'runtime/vae/vae'),
        local_files_only=True).to('cuda:0').eval().requires_grad_(False)
    assert all(p.dtype == torch.float32 for p in vae.parameters())
    torch.cuda.synchronize()
    load_s = time.perf_counter() - load_started
    records, registry = [], []

    for item in items[rank::2]:
        started = time.perf_counter()
        folder = out / 'audio' / item['id']; folder.mkdir(parents=True)
        operations = []
        extracted = {}

        def separate(wave, label):
            tick = time.perf_counter()
            assert wave.ndim == 2 and wave.shape[0] == 2 and np.isfinite(wave).all()
            x = torch.from_numpy(wave.copy())
            mono = x.mean(0); mean, std = mono.mean(), mono.std().clamp_min(1e-8)
            with torch.inference_mode():
                y = apply_model(separator.model, ((x - mean) / std)[None].to('cuda:0'),
                    device='cuda:0', shifts=0, split=True, overlap=.25,
                    progress=False, num_workers=0)[0].cpu() * std + mean
            assert y.shape == (4, 2, wave.shape[-1]) and torch.isfinite(y).all()
            operations.append(dict(operation='separate', label=label, frames=wave.shape[-1],
                wall_s=time.perf_counter()-tick, mean=float(mean), std=float(std)))
            return y.numpy()

        def codec(wave, label):
            tick = time.perf_counter()
            assert wave.shape == (2, 1323000) and np.isfinite(wave).all()
            with torch.inference_mode(), torch.autocast('cuda', enabled=False):
                x = torch.from_numpy(wave.copy())[None].to('cuda:0', dtype=torch.float32)
                z = vae.encode(x).latent_dist.mode()
                y = vae.decode(z).sample.float().cpu()[0].numpy()
            assert y.shape == (2, N) and np.isfinite(y).all()
            operations.append(dict(operation='codec_mode_roundtrip', label=label,
                input_frames=wave.shape[-1], latent_shape=list(z.shape), output_frames=y.shape[-1],
                wall_s=time.perf_counter()-tick))
            return y

        def export(wave, name):
            assert wave.shape == (2, N) and np.isfinite(wave).all()
            path = folder / (name + '.wav')
            sf.write(path, wave.T, SR, subtype='FLOAT')
            return dict(path=str(path), sha256=sha(path), frames=N, source_id=item['source_id'])

        def extract(wave, label):
            # Exactly the same common-support waveform enters the extractor for every arm.
            common = np.ascontiguousarray(wave[:, :N], dtype=np.float32)
            key = hashlib.sha256(common.tobytes()).hexdigest()
            if key not in extracted:
                extracted[key] = separate(common, 'extract/' + label)[separator.model.sources.index('vocals')]
            return extracted[key]

        inputs = {}
        for branch in BRANCHES:
            path = Path(stage_root) / item[branch+'_file']
            assert sha(path) == item[branch+'_sha256']
            wave, rate = sf.read(path, dtype='float32', always_2d=True)
            assert rate == SR and wave.shape == (1323000, 2) and np.isfinite(wave).all()
            inputs[branch] = wave.T.copy()
        reference_vocal = extract(inputs['C'], 'reference_C')
        refs = dict(mix=export(inputs['C'][:, :N], 'reference-mix'),
                    vocal=export(reference_vocal, 'reference-vocal'))
        branches, diagnostics, isolated = {}, {}, {}
        for branch in BRANCHES:
            w = inputs[branch]
            stems = separate(w, 'decompose/' + branch)
            vi = separator.model.sources.index('vocals')
            v = stems[vi]
            a = stems[[i for i in range(4) if i != vi]].sum(axis=0)
            native = v + a
            residual = w - v
            residual_error = float(np.max(np.abs(v + residual - w)))
            assert residual_error <= 2e-6 * max(1., float(np.max(np.abs(w))))
            fv = codec(v, branch+'/vocals')
            mixes = dict(identity=w, separation_only=native,
                codec_only=codec(w, branch+'/mix'),
                codec_after_resum=codec(native, branch+'/native_sum'),
                split_native=fv + codec(a, branch+'/native_accompaniment'),
                split_residual=fv + codec(residual, branch+'/residual_accompaniment'))
            assert set(mixes) == set(ARMS)
            branches[branch] = {}
            for arm in ARMS:
                mix = mixes[arm][:, :N]
                branches[branch][arm] = dict(mix=export(mix, branch+'-'+arm+'-mix'),
                    vocal=export(extract(mix, branch+'/'+arm), branch+'-'+arm+'-vocal'))
            isolated[branch] = dict(separator_vocal=export(v[:, :N], branch+'-isolated-v'),
                codec_vocal=export(fv, branch+'-isolated-Fv'),
                native_accompaniment=export(a[:, :N], branch+'-native-a'),
                residual_accompaniment=export(residual[:, :N], branch+'-residual-a'))
            diagnostics[branch] = dict(input_frames=w.shape[-1],
                raw_frames={arm: wave.shape[-1] for arm, wave in mixes.items()},
                native_resum_mse=float(np.mean((native.astype(np.float64)-w)**2)),
                native_resum_max_abs_error=float(np.max(np.abs(native-w))),
                residual_identity_max_abs_error=residual_error,
                input_rms=float(np.sqrt(np.mean(w.astype(np.float64)**2))),
                input_peak=float(np.max(np.abs(w))),
                support_frames=N, excluded_tail_frames=1323000-N)
        record = dict(item_id=item['id'], source_id=item['source_id'], group=item['group'],
            official_split='train', vocal_class='vocal', references=refs, branches=branches,
            isolated=isolated, diagnostics=diagnostics, operations=operations,
            wall_s=time.perf_counter()-started, extractor_support_frames=N)
        records.append(record)
        dump(out / (item['id']+'-record.json'), record)
        row = {key: '' for key in FIELDS}
        row.update(run_id=uuid.uuid4().hex, date_utc=datetime.now(timezone.utc).isoformat(),
            job=spec['job'], account=spec['account'], code_commit=spec['code_commit'],
            engine_mode='V0_CODEC_MODE_AND_HTDEMUCS_FP32', split='train', n_items=1,
            item_list_sha256=hashlib.sha256(item['id'].encode()).hexdigest(), seed=SETTINGS['seed'],
            other_params_json=json.dumps(dict(operation='v0_diagnostic', source_id=item['source_id'],
                cohort_sha256=spec['cohort_sha256'], separator=SETTINGS,
                vae_mode='mode', tf32=True, support_frames=N)),
            outputs_ref=spec['kernel_ref']+'/v0-inference/result.json',
            wall_s=record['wall_s'], s_per_item=record['wall_s'], gpu_h=record['wall_s']/3600,
            backfilled=0)
        registry.append(row)
        print('V0_INFERRED', rank, item['id'], len(records), flush=True)
    dump(out / f'worker-{rank}.json', dict(rows=records, registry=registry, model_load_s=load_s))


def main(spec):
    assert Path('/kaggle/input').exists(), 'Scientific computation is Kaggle-only'
    started = time.perf_counter()
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest
    runtime = [p for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p) == spec['runtime_sha256']]
    assert len(runtime) == 1
    runtime_root = runtime[0].parent
    for pin in spec['wheels']['files']:
        assert sha(runtime_root/'wheels'/pin['filename']) == pin['sha256']
    # Only VAE assets are read; historical K0 audio and restoration/text weights are not opened.
    for pin in spec['vae_assets']:
        assert pin['path'].startswith('runtime/vae/vae/')
        assert sha(runtime_root/pin['path']) == pin['sha256']
    os.environ['PIP_NO_INDEX'] = '1'
    os.environ['PIP_FIND_LINKS'] = str(runtime_root/'wheels')
    from kaggle_runtime import configure
    configure()
    out = Path('v0-inference'); out.mkdir(exist_ok=False)
    archives = [p for p in Path('/kaggle/input').rglob('analysis-wheels.bin')
                if sha(p) == spec['analysis_wheels']['archive_sha256']]
    assert len(archives) == 1
    target = out/'wheels'; target.mkdir()
    with tarfile.open(archives[0]) as tar:
        assert all(m.isfile() and Path(m.name).name == m.name for m in tar.getmembers())
        tar.extractall(target, filter='data')
    wheels = []
    for pin in spec['analysis_wheels']['files']:
        path = target/pin['filename']; assert sha(path) == pin['sha256']; wheels.append(str(path))
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--no-index', '--no-deps', *wheels], check=True)
    os.environ['TORCH_HOME'] = '/kaggle/working/v0-demucs'
    cache = Path(os.environ['TORCH_HOME'])/'hub/checkpoints'; cache.mkdir(parents=True)
    for pin in spec['demucs_checkpoints']:
        matches = [p for p in Path('/kaggle/input').rglob(pin['file']) if sha(p) == pin['sha256']]
        assert matches
        shutil.copyfile(matches[0], cache/pin['file'])
    stages = [p for p in Path('/kaggle/input').rglob('v-stage/result.json') if sha(p) == spec['stage_sha256']]
    assert len(stages) == 1
    stage = json.loads(stages[0].read_text())
    assert stage['status'] == 'COMPLETE_V_DIAGNOSTIC_STAGING' and stage['cohort_sha256'] == spec['cohort_sha256']
    assert stage['n_sources'] == 8 and [r['source_id'] for r in stage['rows']] == spec['source_ids']
    assert all(r['official_split'] == 'train' and r['group'] in ('EQ', 'Reverb') for r in stage['rows'])
    ctx = mp.get_context('spawn')
    processes = [ctx.Process(target=worker, args=(rank, spec, str(stages[0].parent), str(runtime_root), stage['rows'])) for rank in range(2)]
    for p in processes: p.start()
    for p in processes: p.join()
    assert all(p.exitcode == 0 for p in processes), 'Retain partial evidence; inspect worker failure before remedy'
    workers = [json.loads((out/f'worker-{rank}.json').read_text()) for rank in range(2)]
    rows = {r['source_id']: r for w in workers for r in w['rows']}
    assert len(rows) == 8 and set(rows) == set(spec['source_ids'])
    from runlog import FIELDS
    with (out/'RUN_REGISTRY.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS); writer.writeheader()
        for w in workers: writer.writerows(w['registry'])
    wall = time.perf_counter()-started
    dump(out/'result.json', dict(status='COMPLETE_V0_DIAGNOSTIC_INFERENCE', phase='diagnostic',
        rows=[rows[sid] for sid in spec['source_ids']], source_ids=spec['source_ids'], n_sources=8,
        cohort_sha256=spec['cohort_sha256'], stage_sha256=spec['stage_sha256'], support_frames=N,
        source_hashes=spec['source_hashes'], separator_settings=spec['separator_settings'],
        demucs_checkpoints=spec['demucs_checkpoints'], vae_assets=spec['vae_assets'],
        model_load_s_by_worker=[w['model_load_s'] for w in workers],
        wall_s=wall, gpu_h=2*wall/3600, registry_sha256=sha(out/'RUN_REGISTRY.csv'),
        training_steps=0, diffusion_calls=0, fresh_test_accessed=False,
        vocal_reference='Sep(clean common support).vocals; fixed pseudo-reference',
        extractor_support_frames=N, runtime_assets_only=True))
