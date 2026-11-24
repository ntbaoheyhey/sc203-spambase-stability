"""Pinned-weight CPU cost profile on synthetic windows only; no training job."""
import gc
import json
from pathlib import Path
import resource
import time


def main(spec, started):
    from sonic_panel.fgd_contracts import pinned_json, require_codec_branch, sha256_file
    from stage_original_metadata_v22 import restore
    from train_ec_owner_v22 import unique_pin, check_runtime
    out = Path('encoder-x-cost')
    out.mkdir(exist_ok=False)

    def write(name, value):
        with (out/name).open('x') as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.write('\n')

    def headroom():
        assert not Path('STOP').exists()
        assert time.monotonic()-started < spec['worker_deadline_seconds']

    stage, rows = 'verify-runtime-model-and-source', []
    try:
        headroom()
        for name, digest in spec['source_hashes'].items():
            assert sha256_file(name)==digest, name
        runtime=json.loads(Path('offline-bootstrap/result.json').read_text())
        check_runtime(runtime,spec['account'])
        certificate=pinned_json(spec['encoder_certificate'])
        assert certificate['status']=='PASS_ENCODER_X_CONTRACTS' and certificate['tests']==13
        assert certificate['source_hashes']['sonic_panel/fgd_encoder_x.py']==spec['source_hashes']['sonic_panel/fgd_encoder_x.py']
        ap, lp=spec['gate_archive'],spec['gate_members']
        restore(unique_pin('/kaggle/input',ap['name'],ap),ap,unique_pin('/kaggle/input',lp['name'],lp),lp,Path.cwd())
        require_codec_branch(spec['phase_r_audit'],spec['phase_r_analysis'])
        models={key:dict(path=str(unique_pin('/kaggle/input',pin['name'],pin)),sha256=pin['sha256']) for key,pin in spec['model_files'].items()}
        import numpy as np
        import torch
        from diffusers import AutoencoderOobleck
        from safetensors.torch import load_file
        from sonic_panel.fgd import FGDDecoder, PromptRouter
        from sonic_panel.fgd_encoder_x import EncoderXFGDDecoder, feature_receipt, verify_feature_reuse
        assert not torch.cuda.is_available()
        torch.set_num_threads(2)
        torch.backends.cudnn.benchmark=False
        table=pinned_json(spec['gate_table'])
        prompt=sorted(table['clauses'])[0]
        seed=spec['training']['seed']
        write('intent.json',dict(spec=spec,models=models,real_audio=False,metric_calls=0,optimizer_steps=0))
        for arm in ('FGD','FGD_ENCODER_X'):
            stage=arm+'-load'
            headroom()
            tick=time.monotonic()
            vae=AutoencoderOobleck.from_config(pinned_json(models['vae_config'])).eval()
            vae.load_state_dict(load_file(models['vae_weights']['path']),strict=True)
            vae.requires_grad_(False)
            torch.manual_seed(seed)
            model=(FGDDecoder(vae.decoder,PromptRouter(table),width=32) if arm=='FGD' else EncoderXFGDDecoder(vae.encoder,vae.decoder,PromptRouter(table)))
            model=model.to(device='cpu',dtype=torch.float32)
            assert sum(p.numel() for p in model.parameters() if p.requires_grad)==182099
            loaded=time.monotonic()-tick
            for label,batch,frames in [('training_window',4,64),('full_inference',1,645)]:
                stage=arm+'-'+label
                headroom()
                rng=np.random.default_rng(seed)
                latent=torch.from_numpy(rng.standard_normal((batch,64,frames)).astype(np.float32))
                waveform=torch.from_numpy((0.1*rng.standard_normal((batch,2,frames*2048))).astype(np.float32))
                features=None
                feature_info={}
                if arm=='FGD_ENCODER_X':
                    tick=time.monotonic()
                    features=model.extract_x_features(waveform)
                    extraction_seconds=time.monotonic()-tick
                    import hashlib
                    identity=hashlib.sha256(waveform.numpy().tobytes()).hexdigest()
                    expected=dict(x_sha256=identity,encoder_sha256=models['vae_weights']['sha256'],start_sample=0,source_samples=waveform.shape[-1],hop=2048)
                    receipt=feature_receipt(features,**expected)
                    verify_feature_reuse(features,receipt,**expected)
                    feature_info=dict(extract_seconds=extraction_seconds,feature_bytes=features.numel()*features.element_size(),receipt=receipt)
                    del features
                model.eval()
                tick=time.monotonic()
                with torch.no_grad():
                    predicted=model(latent,waveform,[prompt]*batch)
                forward_seconds=time.monotonic()-tick
                assert predicted.shape==waveform.shape and torch.isfinite(predicted).all()
                row=dict(arm=arm,shape=label,batch=batch,latent_frames=frames,forward_seconds=forward_seconds,load_seconds=loaded,features=feature_info,forward_finite=True)
                if label=='training_window':
                    with torch.no_grad():
                        base=vae.decoder(latent)
                    assert torch.equal(predicted,base), 'Pinned-weight zero initialization must be bit-exact'
                    del predicted,base
                    model.train()
                    tick=time.monotonic()
                    predicted=model(latent,waveform,[prompt]*batch)
                    # Synthetic graph/backward timing only. No C, optimizer, metric or checkpoint.
                    predicted.square().mean().backward()
                    row['forward_backward_seconds']=time.monotonic()-tick
                    assert all(p.grad is None for p in vae.parameters())
                    row['frozen_parameters_unchanged_by_optimizer']=True
                    row['zero_init_bit_exact']=True
                    model.zero_grad(set_to_none=True)
                row['peak_process_rss_kib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
                rows.append(row)
                write(arm.lower()+'-'+label+'.json',row)
                print(json.dumps(dict(event='synthetic_cost_profile',arm=arm,shape=label,forward_seconds=forward_seconds)),flush=True)
                del predicted,latent,waveform
                gc.collect()
            del model,vae
            gc.collect()
        full=next(row for row in rows if row['arm']=='FGD_ENCODER_X' and row['shape']=='full_inference')
        write('result.json',dict(status='PASS_PINNED_ENCODER_X_CPU_COST',rows=rows,source_hashes=spec['source_hashes'],runtime=runtime['runtime'],model_files=spec['model_files'],session_wall_seconds=time.monotonic()-started,real_audio=False,training_steps=0,optimizer_steps=0,scientific_metric_calls=0,gpu_hours=0,weights_saved=False,storage_projection=dict(assumed_uniform_padded_frames=645,training_variants=3990,float32_feature_bytes_per_variant=full['features']['feature_bytes'],full_training_feature_bytes=3990*full['features']['feature_bytes'],policy='Prefer on-demand padded-window features; do not persist all full-resolution features.'),limitations='CPU synthetic cost only; no GPU timing, training quality, cache integration or F1 gate result.'))
    except BaseException as exc:
        write('failure.json',dict(status='PRESERVED_ENCODER_X_COST_FAILURE',stage=stage,error_type=type(exc).__name__,guard=str(exc)[:1000],completed_records=len(rows),real_audio=False,metric_calls=0,gpu_hours=0))
        raise
