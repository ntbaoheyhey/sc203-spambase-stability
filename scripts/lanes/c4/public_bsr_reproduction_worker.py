"""Prospective released BSRNN DT0 validation run; not admitted by intake guards."""
import ast
import hashlib
import importlib.util
import importlib.metadata
import json
import os
from pathlib import Path
import sys
import time
import types
from typing import Any, Dict
import urllib.request
import zipfile


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda:stream.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()


def download(url, path, size, expected):
    path.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=120) as response, path.open('xb') as target:
        total = 0
        while chunk := response.read(1048576):
            total += len(chunk)
            assert total <= size
            target.write(chunk)
    assert total == size and sha(path) == expected


def mounted(relative, expected):
    hits = [p for p in (Path('/')/'kaggle/input').rglob(relative) if p.is_file() and sha(p) == expected]
    assert len(hits) == 1, 'Unique hash-bound public intake input required'
    return hits[0]


def functions(path, names, env):
    nodes = [n for n in ast.parse(Path(path).read_text()).body
             if isinstance(n, ast.FunctionDef) and n.name in names]
    assert len(nodes) == len(names) and {n.name for n in nodes} == set(names)
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), env)
    return env


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    started = time.perf_counter()
    for name, expected in spec['source_hashes'].items():
        assert sha(name) == expected
    authority = spec['authority']
    from public_baseline_guard import PUBLIC_BASELINE_AUTHORITY
    from guards import science_allowed
    assert authority == PUBLIC_BASELINE_AUTHORITY
    science_allowed(dict(authority=authority, new_test_compute=False))
    os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    from src.lanes.c4.eval.c1_runtime import materialize
    materialize(json.loads(Path('src/lanes/c4/eval/c1_sources.json').read_text()), Path.cwd())
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    import numpy as np
    import torch
    import soundfile as sf
    import yaml
    from tqdm import tqdm
    from src.lanes.c4.eval.sisnr import controls as sisnr_controls, evaluate as sisnr
    from src.lanes.c4.eval.msr import multi_mel_snr, frechet_from_embeddings
    from src.lanes.c4.eval.msr_clap import MsrClap
    torch.set_num_threads(2); torch.manual_seed(0); np.random.seed(0)
    assert torch.cuda.is_available() and torch.cuda.device_count() == 1
    assert 'T4' in torch.cuda.get_device_name(0)
    controls = sisnr_controls()
    out = Path('c4-msrbench-bsr'); out.mkdir(exist_ok=False)
    row_path = out/'per_source.jsonl'
    row_path.touch(exist_ok=False)
    intake = json.loads(mounted('c4-msrbench-intake/result.json', spec['intake']['result_sha256']).read_text())
    assert intake['all_pass'] and intake['source_count'] == 250 and intake['official_split'] == 'validation'
    cohort_path = mounted('c4-msrbench-intake/cohort.json', spec['intake']['cohort_sha256'])
    cohort = json.loads(cohort_path.read_text())
    assert cohort['official_split'] == 'validation' and cohort['selection_before_outcomes']
    ids = cohort['source_ids']; assert len(ids) == 250 and ids == sorted(set(ids))
    assert ids == [r['source_id'] for r in cohort['records']]
    archive = mounted('c4-msrbench-intake/Vocals.zip', intake['archive']['sha256'])
    assert archive.stat().st_size == intake['archive']['bytes']
    model_pin = json.loads(Path('src/lanes/c4/baselines/msr_bsrnn_pins.json').read_text())
    base = Path('src/lanes/c4/baselines/vendor/msrkit')
    assert sha(base/'config.yaml') == model_pin['config_sha256']
    config = yaml.safe_load((base/'config.yaml').read_text())
    assert config['model']['params'] == model_pin['params'] and config['model']['name'] == 'MelRNN'
    for row in model_pin['source_files']:
        assert sha(base/row['path']) == row['sha256']
    checkpoint = out/'Vocals.pth'
    pin = model_pin['checkpoint']
    download('https://huggingface.co/'+model_pin['model_repo']+'/resolve/'+model_pin['model_revision']+'/'+pin['filename'],
             checkpoint, pin['bytes'], pin['sha256'])
    sys.path.insert(0, str(base.resolve()))
    module_spec = importlib.util.spec_from_file_location('c4_public_melrnn', base/'models/MelRNN.py')
    module = importlib.util.module_from_spec(module_spec); module_spec.loader.exec_module(module)
    author = functions('outputs/lanes/c4/provenance/reproduction_sources/msrkit_inference.py',
                       ['load_generator','process_audio'],
                       dict(torch=torch, np=np, nn=torch.nn, Dict=Dict, Any=Any,
                            MelRNN=types.SimpleNamespace(MelRNN=module.MelRNN)))
    model = author['load_generator'](config, str(checkpoint), device='cuda:0')
    torch.cuda.synchronize(); torch.cuda.reset_peak_memory_stats()
    setup_s = time.perf_counter()-started
    scalar_s = 0.
    rows, reference_paths, output_paths = [], [], []
    with zipfile.ZipFile(archive) as bundle:
        for index, entry in enumerate(cohort['records']):
            assert entry['official_split'] == 'validation' and entry['condition'] == 'DT0'
            paths = {}
            for role in ['mixture','target']:
                p = out/'inputs'/f'{index:03d}-{role}.flac'; p.parent.mkdir(exist_ok=True)
                with bundle.open(entry[role]['path']) as source, p.open('xb') as target:
                    for chunk in iter(lambda:source.read(1048576), b''):
                        target.write(chunk)
                assert p.stat().st_size == entry[role]['bytes'] and sha(p) == entry[role]['sha256']
                paths[role] = p
            mixture, sr = sf.read(paths['mixture'])
            clean, target_sr = sf.read(paths['target'])
            assert sr == target_sr == 48000 and mixture.shape == clean.shape == (480000,2)
            assert np.isfinite(mixture).all() and np.isfinite(clean).all()
            torch.cuda.synchronize(); tick = time.perf_counter()
            prediction = author['process_audio'](mixture.T, model, device='cuda:0')
            torch.cuda.synchronize(); inference_s = time.perf_counter()-tick
            assert prediction.shape == (2,480000) and np.isfinite(prediction).all()
            output = out/'predictions'/f'{index:03d}.flac'; output.parent.mkdir(exist_ok=True)
            sf.write(output, prediction.T, sr)
            rendered, output_sr = sf.read(output)
            assert output_sr == sr and rendered.shape == clean.shape and np.isfinite(rendered).all()
            info = sf.info(output)
            assert info.subtype == 'PCM_16', 'Retain author default FLAC transport'
            tick = time.perf_counter()
            sisnr_record = sisnr(clean.T,rendered.T)
            mmsnr_record = multi_mel_snr(clean.T,rendered.T,sr)
            scalar_s += time.perf_counter()-tick
            row = dict(source_id=entry['source_id'], input=entry['mixture'], target=entry['target'],
                       output=dict(path=str(output.relative_to(out)), sha256=sha(output), bytes=output.stat().st_size,
                                   sample_rate=sr, frames=info.frames, channels=info.channels, subtype=info.subtype),
                       inference_s=inference_s, sisnr=sisnr_record, mmsnr=mmsnr_record)
            rows.append(row); reference_paths.append(str(paths['target'])); output_paths.append(str(output))
            with row_path.open('a') as stream:
                stream.write(json.dumps(row,allow_nan=False)+'\n')
    bsr_peak = dict(allocated=torch.cuda.max_memory_allocated(), reserved=torch.cuda.max_memory_reserved())
    del model
    torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()
    clap_started = time.perf_counter()
    clap_pin = json.loads(Path('src/lanes/c4/eval/msr_clap_pin.json').read_text())
    model_root = out/'clap'
    for pin in clap_pin['files']:
        download('https://huggingface.co/'+clap_pin['repo']+'/resolve/'+clap_pin['revision']+'/'+pin['filename'],
                 model_root/pin['filename'], pin['bytes'], pin['sha256'])
    clap = MsrClap(model_root, device='cuda:0')
    original = functions('src/lanes/c4/eval/vendor/msrkit/calculate_metrics.py',
                         ['get_clap_embeddings'], dict(np=np, torch=torch, sf=sf, tqdm=tqdm))
    embeddings = {}
    for name, paths in [('reference',reference_paths),('prediction',output_paths)]:
        np.random.seed(0)
        values = original['get_clap_embeddings'](paths, clap.model, clap.processor, 'cuda:0', batch_size=16)
        assert values.shape == (500,512) and np.isfinite(values).all(), 'No missing CLAP source/channel rows'
        embeddings[name] = values
        np.save(out/(name+'-embeddings.npy'),values)
    fad = frechet_from_embeddings(embeddings['reference'],embeddings['prediction'],source_count=250,
            embedding_id='msrkit_transformers_clap_htsat_unfused_stereo_channels')
    clap_fad_s = time.perf_counter()-clap_started
    controls['complete_fad_population'] = fad['status'] == 'VALID' and fad['embedding_rows'] == [500,500]
    complete = all(r[k]['status'] == 'VALID' for r in rows for k in ['sisnr','mmsnr'])
    summary = {k:float(np.mean([r[k]['value'] for r in rows])) if complete else None for k in ['sisnr','mmsnr']}
    summary['fad_clap'] = fad
    passed = complete and all(controls.values())
    result = dict(status='COMPLETE_C4_PUBLIC_BSR_REPRODUCTION' if passed else 'INCOMPLETE_C4_PUBLIC_BSR_REPRODUCTION',
                  all_pass=passed, source_hashes=spec['source_hashes'], authority=authority, controls=controls,
                  intake=spec['intake'], source_ids=ids, source_count=len(rows), expected_source_count=250,
                  summary=summary, per_source_sha256=sha(row_path),
                  embeddings=[dict(path=n+'-embeddings.npy',sha256=sha(out/(n+'-embeddings.npy')),
                                   shape=list(v.shape)) for n,v in embeddings.items()],
                  source_commit=model_pin['commit'], checkpoint=model_pin['checkpoint'],
                  model_revision=model_pin['model_revision'], config=model_pin['params'],
                  clap_revision=clap_pin['revision'], metric_device='cuda:0 CLAP; CPU scalar/covariance',
                  runtime_lock_sha256=sha('runtime-lock.json'),
                  packages={n:importlib.metadata.version(n) for n in
                            ['torch','torchaudio','numpy','scipy','transformers','soundfile','einops']},
                  bsr_memory=bsr_peak, clap_peak_allocated_bytes=torch.cuda.max_memory_allocated(),
                  clap_peak_reserved_bytes=torch.cuda.max_memory_reserved(),
                  wall_s=time.perf_counter()-started, gpu_h=None, gpu=torch.cuda.get_device_name(0), used_gpus=1,
                  setup_s=setup_s, synchronized_inference_s=sum(r['inference_s'] for r in rows),
                  scalar_metrics_s=scalar_s, clap_setup_embedding_fad_s=clap_fad_s,
                  tf32=dict(matmul=torch.backends.cuda.matmul.allow_tf32,cudnn=torch.backends.cudnn.allow_tf32),
                  official_split='validation', training_steps=0, quality_selection=False, c2_dependent=False,
                  author_environment_reproduced=False, historical_paper_parity='UNRESOLVED_EXACT_BINDINGS',
                  published_numbers_used_for_selection=False,
                  scope='Released checkpoint/author inference functions on full fixed vocal DT0 public validation; no Method B claim')
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    assert passed, 'Missing public reproduction records; do not drop or replace sources'
