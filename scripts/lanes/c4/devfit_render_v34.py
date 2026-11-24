"""Kaggle entry point for the fixed no-X decoder and Apollo POST."""
from argparse import Namespace
from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys
import time


def read(path):
    return json.loads(Path(path).read_text())


def dft0_renderer(spec):
    from k0_wheel_runtime import k0_wheel_runtime
    from bind_latent_release import bind_manifest
    from sonicmaster_cli_worker import mounted
    k0_wheel_runtime(spec)
    from iad.render import render
    root = Path('/')/'kaggle'/'input'
    waveform = mounted('c3-v33-waveforms/result.json', spec['wave_sha'])
    checkpoint = mounted(spec['checkpoint_path'], spec['checkpoint_sha'])
    vae, = root.glob('**/runtime/vae/vae/config.json')
    train, train_root = bind_manifest(spec['training_data'], {
        'C3_TRAIN_manifest.json': Path('C3_TRAIN_manifest.json').read_text()
    }, root, Path('c4-train-prefix'))
    common = dict(manifest=str(waveform), manifest_sha256=spec['wave_sha'],
                  data_root=str(waveform.parent), training_manifest=str(train),
                  training_manifest_sha256=spec['training_data']['result_sha256'],
                  training_data_root=str(train_root), vae_dir=str(vae.parent),
                  checkpoint=str(checkpoint), checkpoint_sha256=spec['checkpoint_sha'],
                  code_commit=spec['render_commit'], membership='DEV_FIT_rows.jsonl',
                  membership_sha256=spec['membership_sha'], split_lock_sha256=spec['split_sha'],
                  waveform_kernel_ref=spec['wave_ref'], render_kernel_ref=spec['kernel_ref'],
                  profile='full', strengths='1', latent_contract_sha256=spec['contract_sha'])
    def run(part):
        latent = mounted('c3-v33-latents/result.json', part['latent_sha'])
        output = part['output']
        manifest = render(Namespace(**common, row_start=part['start'], row_count=len(part['ids']),
            output=output, latent_manifest=str(latent), latent_manifest_sha256=part['latent_sha'],
            latent_data_root=str(latent.parent), latent_kernel_ref=part['latent_ref']))
        if manifest['checkpoint_step'] != 2000 or manifest['latent_source'] != 'sonic':
            raise ValueError('Expected the completed practical E3 checkpoint')
        rows = []
        for row in manifest['rows']:
            if row['arm'] != 'DFT0_SONIC' or row['input_x'] is not None or row['w'] != 1:
                raise ValueError('A practical no-X output is required')
            pin = {k:row[k] for k in ('sha256','pcm_float32_sha256','frames','sample_rate','channels')}
            pin.update(path=str(Path(output)/row['path']), subtype='FLOAT', scoring_support=row['score_support'])
            rows.append(dict(row_id=row['row_id'],source_id=row['source_id'],output=pin))
        return rows
    return run


def post_renderer(spec):
    from v33_post_worker import main as apollo
    from src.lanes.c4.baselines.v33_contract import canonical_hash
    def run(part):
        manifest = read(part['manifest'])
        apollo(dict(source_hashes=spec['source_hashes'], input_manifest=manifest,
                    input_manifest_sha256=canonical_hash(manifest), output_dir=part['output']))
        records = read(Path(part['output'])/'result.json')['rows']
        return [dict(row_id=r['pair_id'],source_id=r['source_id'],output=r['output']) for r in records]
    return run


def main(spec):
    started = time.monotonic()
    if not (Path('/')/'kaggle'/'input').is_dir():
        raise RuntimeError('Only Kaggle may access waveforms, models and latents')
    for path, digest in spec['source_hashes'].items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != digest:
            raise ValueError('Embedded file changed: '+path)
    # Record allocation before the single-device Apollo worker restricts CUDA visibility.
    import torch
    allocated = torch.cuda.device_count()
    if allocated < 1 or not torch.cuda.is_available():
        raise RuntimeError('Expected CUDA for the DEV_FIT model')
    if spec['arm'] == 'POST':
        # The author worker sets device visibility before its first CUDA operation.
        # Run it in a fresh process to preserve that behaviour after the probe above.
        def run(part):
            job = Path('post-part.json')
            job.write_text(json.dumps(dict(source_hashes=spec['source_hashes'], part=part)))
            subprocess.run([sys.executable, __file__, str(job)], check=True,
                           env=dict(os.environ, CUDA_VISIBLE_DEVICES='0'))
            return read('post-rows.json')
    elif spec['arm'] == 'FOCUS':
        from strong_focus_v34 import focus_renderer
        run = focus_renderer(spec)
    elif spec['arm'] == 'DFT0':
        run = dft0_renderer(spec)
    else:
        raise ValueError('Unexpected DEV_FIT arm')
    directory = Path('c4-v34'); directory.mkdir(exist_ok=True)
    path = directory/'result.json'
    result = dict(status='PARTIAL_CHECKPOINT', all_pass=False, arm=spec['arm'], split='DEV_FIT',
                  config_sha=spec['config_sha'], kernel_ref=spec['kernel_ref'], rows=[],
                  completed=[], allocated_gpus=allocated, used_gpus=1, metric_calls=0)
    expected = {rid:sid for p in spec['parts'] for rid,sid in zip(p['ids'],p['sources'])}
    if len(expected) != sum(len(p['ids']) for p in spec['parts']):
        raise ValueError('Duplicate pair in the planned DEV_FIT cohort')
    prior = spec.get('previous')
    if prior:
        if prior['config_sha'] != result['config_sha'] or prior['arm'] != result['arm']:
            raise ValueError('Resume configuration differs')
        result.update(rows=prior['rows'], completed=prior['completed'])
    def save():
        result['wall_s'] = time.monotonic()-started
        result['gpu_h'] = result['wall_s']*allocated/3600
        result['n_sources'] = len({r['source_id'] for r in result['rows']})
        temp = path.with_suffix('.tmp')
        temp.write_text(json.dumps(result,ensure_ascii=False,allow_nan=False)+'\n')
        temp.replace(path)
    save()
    try:
        for part in spec['parts']:
            if part['output'] in result['completed']:
                continue
            if result['completed'] and time.monotonic()-started > spec['timeout_s']-spec['part_margin_s']:
                return
            rows = run(part)
            if ([r['row_id'] for r in rows] != part['ids'] or
                    [r['source_id'] for r in rows] != part['sources']):
                raise ValueError('Output differs from planned complete source groups')
            for row in rows:
                if not Path(row['output']['path']).is_file():
                    raise FileNotFoundError(row['output']['path'])
                row['kernel_ref'] = spec['kernel_ref']
            result['rows'].extend(rows)
            result['completed'].append(part['output'])
            save()
        if [(r['row_id'],r['source_id']) for r in result['rows']] != list(expected.items()):
            raise ValueError('Incomplete or reordered panel')
        result.update(status='COMPLETE_C4_DEV_FIT_RENDER',all_pass=True)
        save()
    except Exception as error:
        result['exception'] = type(error).__name__
        save()
        raise


if __name__ == '__main__':
    sys.path.insert(0,str(Path.cwd()))
    local = read(sys.argv[1])
    rows = post_renderer(local)(local['part'])
    Path('post-rows.json').write_text(json.dumps(rows, allow_nan=False))
