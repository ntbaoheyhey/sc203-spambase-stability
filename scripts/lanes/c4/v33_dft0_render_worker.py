"""Render a completed C4 oracle decoder with the unchanged tested C2 renderer."""
from argparse import Namespace
import json
from pathlib import Path
import sys
import time

from v33_dft0_full_worker import sha


def mounted(relative, expected):
    matches = [p for p in (Path('/')/'kaggle/input').glob('**/'+relative)
               if p.is_file() and sha(p) == expected]
    assert len(matches) == 1, 'A unique hash-bound remote input is required'
    return matches[0]


def main(spec):
    assert (Path('/')/'kaggle/working').is_dir()
    started = time.perf_counter()
    for name, expected in spec['source_hashes'].items():
        assert sha(name) == expected
    from src.lanes.c4.baselines.v33_dft0_delivery import validate_delivery
    from src.lanes.c4.baselines.v33_render_contract import validate_render_inputs
    training = validate_delivery(json.loads(Path(spec['training_delivery_path']).read_text()))
    renderer = json.loads(Path(spec['renderer_delivery_path']).read_text())
    contract = validate_render_inputs(spec['render_contract'], training, renderer, spec['input_manifest'])
    out = Path('c4-v33-dft0-render'); out.mkdir(exist_ok=False)
    stage = 'GPU_PREFLIGHT'
    try:
        import torch
        names = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
        accelerator = dict(cuda_available=torch.cuda.is_available(), visible_gpu_count=len(names),
                           names=names, used_gpus=1, torch_version=str(torch.__version__))
        (out/'accelerator.json').write_text(json.dumps(accelerator, indent=2)+'\n')
        assert accelerator['cuda_available'] and len(names) == 2 and all('T4' in n for n in names)
        stage = 'OFFLINE_RUNTIME'
        namespace = {'__name__': 'pinned_c2_runtime', '__file__': 'pinned_c2_runtime.py'}
        exec(compile(training['c2_worker_source'], namespace['__file__'], 'exec'), namespace)
        runtime = namespace['offline_runtime'](training['c2_spec'])
        (out/'runtime.json').write_text(json.dumps(runtime, indent=2)+'\n')
        code = out/'iad-code'; code.mkdir()
        for name, body in renderer['files'].items():
            target = code/name
            assert not Path(name).is_absolute() and '..' not in Path(name).parts
            target.parent.mkdir(parents=True, exist_ok=True); target.write_text(body)
        sys.path.insert(0, str(code.resolve()))
        stage = 'INPUT_BINDING'
        dev = mounted('c3-v33-waveforms/result.json', contract['dev_result_sha256'])
        train = mounted('c3-v33-waveforms/result.json', training['training_contract']['manifest_sha256'])
        checkpoint = mounted(training['dft0_spec']['output_name']+'/latest.pt', contract['checkpoint_sha256'])
        configs = list((Path('/')/'kaggle/input').glob('**/runtime/vae/vae/config.json'))
        assert len(configs) == 1
        member = Path(spec['membership_path'])
        assert sha(member) == contract['membership_sha256']
        args = dict(manifest=str(dev), manifest_sha256=contract['dev_result_sha256'],
            split_lock_sha256=contract['split_lock_sha256'], data_root=str(dev.parent),
            training_manifest=str(train), training_manifest_sha256=training['training_contract']['manifest_sha256'],
            training_data_root=str(train.parent), vae_dir=str(configs[0].parent),
            checkpoint=str(checkpoint), checkpoint_sha256=contract['checkpoint_sha256'],
            output='c4-v33-dft0-audio', code_commit=contract['render_code_commit'],
            membership=str(member), membership_sha256=contract['membership_sha256'],
            waveform_kernel_ref=renderer['dev_source']['ref'], render_kernel_ref=spec['kernel_ref'],
            profile='fast', strengths='1', row_start=0, row_count=28,
            latent_manifest=None, latent_manifest_sha256=None, latent_data_root=None,
            latent_contract_sha256=None, latent_kernel_ref=None)
        stage = 'RENDER'
        from iad.render import render
        rendered = render(Namespace(**args))
        assert rendered['checkpoint_step'] == 400 and rendered['latent_source'] == 'oracle'
        assert rendered['n_sources'] == 4 and len(rendered['rows']) == 28
        assert [r['row_id'] for r in rendered['rows']] == contract['row_ids']
        assert all(r['arm'] == 'DFT0_ORACLE' and r['input_x'] is None and r['w'] == 1
                   and r['frames'] == 1323000 and r['score_support'] == [0, 1320960]
                   for r in rendered['rows'])
        result = dict(status='COMPLETE_C4_DFT0_RENDER', all_pass=True, source_hashes=spec['source_hashes'],
            render_contract=contract, split='DEV_FIT', n_sources=4, n_rows=28,
            manifest_sha256=sha(Path(args['output'])/'manifest.json'),
            scoring_request_sha256=sha(Path(args['output'])/'scoring_request.json'),
            implementation_owner='C2', artifact_owner='C4', allocated_gpus=2, used_gpus=1,
            input_x_to_model=False, metric_calls=0, quality_scores_read=False,
            wall_s=time.perf_counter()-started, gpu_h=None,
            scope='Full E2 oracle upper bound; not the practical E3 DFT0 baseline')
    except Exception as error:
        result = dict(status='ERROR_C4_DFT0_RENDER', all_pass=False, source_hashes=spec['source_hashes'],
            stage=stage, exception_type=type(error).__name__, wall_s=time.perf_counter()-started,
            metric_calls=0, quality_scores_read=False)
        (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
        raise
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
