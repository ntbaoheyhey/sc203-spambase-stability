"""Same-owner runtime restore and pinned downloads for one Kaggle GPU probe."""
from datetime import datetime, timezone
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import time
import uuid
from urllib.parse import urlencode, urlparse


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import requests
    started = time.perf_counter()
    out = Path('audiosr-cost'); out.mkdir()
    record = dict(status='ERROR_AUDIOSR_COST_PROBE', utc=datetime.now(timezone.utc).isoformat(),
        model_calls=0, metric_calls=0, official_test_accessed=False, quality_verdict='NOT_MEASURED',
        source_hashes=spec['source_hashes'], environment_result_sha256=spec['environment_result_sha256'])
    child_started = False

    def fetch(url, target, expected_sha, limit):
        h = hashlib.sha256(); size = 0
        with requests.get(url, stream=True, timeout=120) as response:
            response.raise_for_status()
            with target.open('wb') as stream:
                for block in response.iter_content(1024 * 1024):
                    size += len(block); assert size <= limit
                    h.update(block); stream.write(block)
        assert h.hexdigest() == expected_sha
        return dict(path=str(target), sha256=h.hexdigest(), bytes=size)

    try:
        assert shutil.disk_usage('.').free > 15_000_000_000
        matches = [p for p in Path('/kaggle/input').rglob('audiosr-env/result.json')
                   if sha(p) == spec['environment_result_sha256']]
        assert len(matches) == 1, 'Expected unique same-owner environment mount'
        env_result = json.loads(matches[0].read_text())
        archive_pin = env_result['environment_archive']
        assert archive_pin == spec['environment_archive']
        archive = matches[0].parent / archive_pin['path']
        assert archive.stat().st_size == archive_pin['bytes'] and sha(archive) == archive_pin['sha256']
        record['archive_verified'] = archive_pin
        runtime = Path('audiosr-runtime').absolute()
        assert not runtime.exists()
        with tarfile.open(archive) as bundle:
            assert all(p.name == 'audiosr-runtime' or p.name.startswith('audiosr-runtime/') for p in bundle.getmembers())
            bundle.extractall(Path.cwd(), filter='data')
        sources = [p for p in (runtime / 'source').iterdir() if (p / 'audiosr/pipeline.py').exists()]
        assert len(sources) == 1
        source = sources[0]
        for name, digest in spec['upstream_file_hashes'].items():
            assert sha(source / name) == digest, name
        assert sha(runtime / 'requirements.lock') == spec['requirements_lock_sha256']
        record['upstream_source_hashes_verified'] = len(spec['upstream_file_hashes'])
        item = spec['source']; dataset = 'amaai-lab/SonicMasterDataset'
        assert item['official_split'] == 'train'
        query = urlencode(dict(dataset=dataset, config='default', split='train', offset=item['global_index'], length=1))
        response = requests.get('https://datasets-server.huggingface.co/rows?' + query, timeout=60)
        response.raise_for_status(); wrapped = response.json()['rows'][0]; row = wrapped['row']
        meta = json.loads(row['meta']) if isinstance(row['meta'], str) else row['meta']
        assert wrapped['row_idx'] == item['global_index'] and str(row['id']) == item['id']
        assert str(meta['source_id']) == item['source_id'] and meta['split'] == 'train'
        assert all(meta[k] == item[k] for k in ['prompt', 'alt_prompt', 'clip_start', 'clip_end'])
        url = row['input_flac'][0]['src']; parsed = urlparse(url)
        prefix = f'/cached-assets/{dataset}/--/{spec["dataset_revision"]}/--/default/train/{item["global_index"]}/input_flac/'
        assert parsed.scheme == 'https' and parsed.netloc == 'datasets-server.huggingface.co' and parsed.path.startswith(prefix)
        input_path = out.absolute() / 'X.flac'
        record['input_download'] = fetch(url, input_path, item['X_flac_sha256'], 25_000_000)
        checkpoint = spec['checkpoint']
        checkpoint_path = runtime / 'pytorch_model.bin'
        url = 'https://huggingface.co/' + checkpoint['repo'] + '/resolve/' + checkpoint['revision'] + '/pytorch_model.bin'
        record['checkpoint_download'] = fetch(url, checkpoint_path, checkpoint['sha256'], checkpoint['bytes'])
        assert checkpoint_path.stat().st_size == checkpoint['bytes']
        record['setup_wall_s'] = time.perf_counter() - started
        child = dict(spec, out=str(out.absolute()), input_path=str(input_path), checkpoint_path=str(checkpoint_path))
        child_path = out.absolute() / 'model-spec.json'; child_path.write_text(json.dumps(child, indent=2) + '\n')
        child_script = Path('audiosr_cost_model.py').absolute()
        env = dict(os.environ, PYTHONNOUSERSITE='1', PYTHONPATH=str(source),
            HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_HOME=str(runtime / 'hf-cache'),
            CUDA_VISIBLE_DEVICES='0', PYTHONHASHSEED='42', OMP_NUM_THREADS='2', MKL_NUM_THREADS='2')
        with (out / 'model.log').open('w') as log:
            child_started = True
            proc = subprocess.run([str(runtime / 'venv/bin/python'), str(child_script), str(child_path)],
                cwd=runtime, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=1800)
        model_result = json.loads((out / 'model-result.json').read_text())
        record.update(model_result=model_result, model_calls=model_result['model_calls'],
                      status=model_result['status'], child_returncode=proc.returncode)
        assert proc.returncode == 0, 'Model worker failure; retained log and result'
    except Exception as exc:
        if child_started:
            partial = next((p for p in [out / 'model-result.json', out / 'model-progress.json'] if p.exists()), None)
            record['model_calls'] = None
            if partial is not None:
                record['partial_model_result'] = json.loads(partial.read_text())
                record['model_calls'] = record['partial_model_result']['model_calls']
        record['status'] = 'ERROR_AUDIOSR_COST_PROBE'
        record['error'] = dict(type=type(exc).__name__, detail=re.sub(r'https?://\S+', '[URL]', str(exc))[:2000])
    finally:
        record['wall_s'] = time.perf_counter() - started
        record['gpu_h'] = record['wall_s'] * 2 / 3600
        record['gpu_h_scope'] = 'Dual-T4 session wall x2; model uses only cuda:0'
        from runlog import FIELDS
        row = {key: '' for key in FIELDS}
        row.update(run_id=uuid.uuid4().hex, date_utc=record['utc'], job=spec['job'],
            account=spec['account'], code_commit=spec['code_commit'],
            engine_mode='AUDIOSR_COST_PROBE_FP32', flag_2gpu=0, flag_vae_fp16=0, flag_amp=0,
            split='train', n_items=1,
            item_list_sha256=hashlib.sha256((spec['source']['id'] + '\n').encode()).hexdigest(),
            steps=50, solver='DDIM', guidance=3.5, seed=42, precision_vae='float32',
            chunk_mode='one_fixed_15s_chunk', clamp=1,
            other_params_json=json.dumps(dict(operation='generality_cost_probe',
                source_id=spec['source']['source_id'], model_dtype='float32',
                status=record['status'], model_calls=record['model_calls'], metric_calls=0,
                settings=spec['settings'], allocated_gpu_count=2, model_gpu_indices=[0],
                wall_scope='whole worker including setup; not first-chunk timing',
                quality_measured=False), sort_keys=True),
            outputs_ref=spec['kernel_ref'] + '/audiosr-cost/result.json',
            wall_s=record['wall_s'], s_per_item=record['wall_s'], gpu_h=record['gpu_h'], backfilled=0)
        with (out / 'RUN_REGISTRY.csv').open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS); writer.writeheader(); writer.writerow(row)
        record['registry_sha256'] = sha(out / 'RUN_REGISTRY.csv')
        record['files'] = [dict(path=p.name, sha256=sha(p), bytes=p.stat().st_size)
                           for p in sorted(out.iterdir()) if p.is_file() and p.suffix in ['.json', '.log', '.csv']]
        (out / 'result.json').write_text(json.dumps(record, indent=2) + '\n')
    if record['status'].startswith('ERROR'):
        raise RuntimeError('AudioSR cost probe failed; retained audiosr-cost/result.json')
