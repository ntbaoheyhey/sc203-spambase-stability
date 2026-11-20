"""Render a hash-bound IAD checkpoint on private DEV_FIT; no local scoring."""
import hashlib
import json
from pathlib import Path
import sys
import time
import tempfile


def digest(path):
    value=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''): value.update(block)
    return value.hexdigest()


def find_input(relative,expected):
    matches=[path for path in (Path('/')/'kaggle'/'input').glob('**/'+relative)
             if digest(path)==expected]
    if len(matches)!=1:
        raise ValueError('Expected one hash-bound input: '+relative)
    return matches[0]


def main_render(spec,files):
    working=Path('/')/'kaggle'/'working';assert working.is_dir()
    receipt=working/'iad-render-runtime';receipt.mkdir(exist_ok=False)
    code=working/'iad-code';code.mkdir(exist_ok=False)
    started=time.monotonic();stage='SOURCE_SETUP'
    vocal_runtime = None
    try:
        for name,body in files.items():
            relative=Path(name)
            assert not relative.is_absolute() and '..' not in relative.parts
            assert hashlib.sha256(body.encode()).hexdigest()==spec['embedded_hashes'][name]
            path=code/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(body)
        sys.path.insert(0,str(code))
        stage='GPU_PREFLIGHT'
        gpu_preflight()
        stage='OFFLINE_RUNTIME'
        runtime=k0_wheel_runtime(spec)
        if spec.get('separator'):
            stage = 'VOCAL_RUNTIME'
            vocal_runtime = tempfile.TemporaryDirectory(prefix='iad-vocal-runtime-')
            install_vocal_runtime(spec['separator'], Path(vocal_runtime.name), find_input)
        (receipt/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
        from argparse import Namespace
        from iad.render import render
        stage='INPUT_BINDING'
        train=spec['training'];dev=spec['dev'];latent=spec.get('latent')
        manifest=find_input('c3-v33-waveforms/result.json',dev['result_sha256'])
        if train['latent_source']=='sonic' and train['c3_data'].get('mounted_result_sha256'):
            from bind_latent_release import bind_manifest
            training_manifest,training_data_root=bind_manifest(
                train['c3_data'],files,Path('/')/'kaggle'/'input',working/'iad-inputs')
        else:
            training_manifest=find_input(train['manifest_relative'],train['manifest_sha256'])
            training_data_root=training_manifest.parent
        checkpoint=find_input('iad-train/latest.pt',train['checkpoint_sha256'])
        vae_configs=list((Path('/')/'kaggle'/'input').glob('**/runtime/vae/vae/config.json'))
        assert len(vae_configs)==1
        args=dict(manifest=str(manifest),manifest_sha256=dev['result_sha256'],
            split_lock_sha256=dev['split_lock_sha256'],data_root=str(manifest.parent),
            training_manifest=str(training_manifest),training_manifest_sha256=train['manifest_sha256'],
            training_data_root=str(training_data_root),vae_dir=str(vae_configs[0].parent),
            checkpoint=str(checkpoint),checkpoint_sha256=train['checkpoint_sha256'],
            output=str(working/'iad-render'),code_commit=spec['code_commit'],
            membership=str(code/'DEV_FIT_rows.jsonl'),membership_sha256=spec['membership_sha256'],
            waveform_kernel_ref=dev['kernel_ref'],render_kernel_ref=spec['kernel_ref'],
            profile=spec['profile'],strengths=','.join(str(w) for w in spec['strengths']),
            row_start=spec['row_start'],row_count=spec['row_count'],latent_manifest=None,
            latent_manifest_sha256=None,latent_data_root=None,latent_contract_sha256=None,
            latent_kernel_ref=None)
        if latent:
            latents=find_input('c3-v33-latents/result.json',latent['result_sha256'])
            args.update(latent_manifest=str(latents),latent_manifest_sha256=latent['result_sha256'],
                latent_data_root=str(latents.parent),latent_contract_sha256=latent['contract_sha256'],
                latent_kernel_ref=latent['kernel_ref'])
        stage='RENDER'
        if spec.get('segments'):
            args.update(spec.get('conditioning', {}))
            result = render_segments(spec, args, working, render, started)
        else:
            result=render(Namespace(**args))
            assert result['checkpoint_step']==train['steps'] and result['latent_source']==train['latent_source']
            result=dict(status='COMPLETE_IAD_RENDER',n_sources=result['n_sources'],
                n_rows=len(result['rows']),checkpoint_sha256=train['checkpoint_sha256'],
                manifest_sha256=digest(working/'iad-render/manifest.json'),
                scoring_request_sha256=digest(working/'iad-render/scoring_request.json'),
                wall_s=time.monotonic()-started,quality_metrics_computed=0,code_commit=spec['code_commit'])
    except Exception as error:
        result=dict(status='ERROR',stage=stage,error=repr(error),wall_s=time.monotonic()-started,
                    quality_metrics_computed=0)
        (receipt/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        raise
    finally:
        if vocal_runtime is not None:
            vocal_runtime.cleanup()
    (receipt/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)
