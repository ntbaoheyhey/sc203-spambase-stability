"""Exercise matched prompt/vocal ablations on native TRAIN and DEV_FIT windows."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time


def install_vocal_runtime(pins, work):
    from iad.round2 import HTDEMUCS_FILE, HTDEMUCS_SHA
    archive = find_input('analysis-wheels.bin', pins['archive_sha256'])
    wheels = []
    with tarfile.open(archive) as source:
        for entry in pins['files']:
            name = entry['filename']
            if Path(name).name != name:
                raise ValueError('Invalid wheel name')
            member = source.getmember(name)
            if not member.isfile() or member.size != entry['bytes']:
                raise ValueError('Incorrect wheel in the private runtime')
            path = work/name
            with source.extractfile(member) as stream, path.open('wb') as target:
                shutil.copyfileobj(stream, target)
            if digest(path) != entry['sha256']:
                raise ValueError('Wheel differs from the C4 runtime')
            wheels.append(str(path))
    submitit = pins['submitit']
    wheels.append(str(find_input('k0-stage/wheels/'+submitit['filename'],submitit['sha256'])))
    subprocess.run([sys.executable,'-m','pip','install','-q','--no-index','--no-deps',*wheels],check=True)
    cache = work/'torch'/'hub'/'checkpoints'
    cache.mkdir(parents=True)
    os.environ['TORCH_HOME'] = str(work/'torch')
    (cache/HTDEMUCS_FILE).symlink_to(find_input(HTDEMUCS_FILE,HTDEMUCS_SHA))


def smoke_rows(data):
    selected = []
    for label in ('vocal','instrumental'):
        for row in data.rows:
            if row['c3_record'].get('vocal_label') == label and row['source_id'] not in {r['source_id'] for r in selected}:
                selected.append(row)
                break
    for row in data.rows:
        if len(selected) == 2:
            break
        if row['source_id'] not in {r['source_id'] for r in selected}:
            selected.append(row)
    if len(selected) != 2:
        raise ValueError('The mechanics smoke needs two different sources per split')
    return selected


def run_ablations(train, dev, vae, device):
    import torch
    from iad.model import IADDecoder
    from iad.losses import ReconstructionLoss
    from iad.round2 import Round2Inputs, VocalCache
    from iad.nct_contract import HOP
    frames, halo = 12, 2*HOP
    selected = {split:smoke_rows(data) for split,data in [('TRAIN',train),('DEV_FIT',dev)]}
    stem_cache = VocalCache(device)
    objective = ReconstructionLoss().to(device)
    variants = []
    for prompt, vocal_mode in [('labels','stem'),('null','stem'),('labels','null')]:
        torch.manual_seed(20333)
        model = IADDecoder(vae, width=32, prompt_mode=prompt, vocal_mode=vocal_mode).to(device)
        optimizer = torch.optim.AdamW(model.trainable_parameters(), lr=1e-4, weight_decay=0.0)
        trace = []
        for split, dataset in [('TRAIN',train),('DEV_FIT',dev)]:
            training = split == 'TRAIN'
            model.train(training)
            inputs = Round2Inputs(model, dataset, device, cache=stem_cache)
            for row in selected[split]:
                start = 16*HOP
                c, x, z = dataset.crop(row, start=start, frames=frames,
                                       latent_source='sonic', no_x=False, chunk_index=0)
                c,x,z = [v[None].to(device) for v in (c,x,z)]
                extra = inputs.for_row(row, start, frames*HOP)
                with torch.set_grad_enabled(training):
                    y = model(z,x,w=1,**extra)
                    if y.shape != c.shape or not torch.isfinite(y).all():
                        raise ValueError('Nonfinite or wrong-length native smoke output')
                    if training:
                        optimizer.zero_grad(set_to_none=True)
                        loss,_ = objective(y[...,halo:-halo],c[...,halo:-halo])
                        if not torch.isfinite(loss):
                            raise ValueError('Nonfinite smoke objective')
                        loss.backward()
                        torch.nn.utils.clip_grad_norm_(list(model.trainable_parameters()),1.0,error_if_nonfinite=True)
                        optimizer.step()
                    elif not torch.equal(model(z,None,w=0),vae.decoder(z)):
                        raise ValueError('Round-two off-path differs from the original decoder')
                trace.append(dict(split=split, row_id=row['row_id'],source_id=row['source_id'],
                                  frames=frames, optimizer_step=training, finite=True))
        variants.append(dict(prompt_mode=prompt,vocal_mode=vocal_mode,records=trace,
                             trainable_parameters=model.architecture()['trainable_parameters']))
    if len({v['trainable_parameters'] for v in variants}) != 1:
        raise ValueError('Ablations changed the trainable parameter budget')
    return dict(variants=variants, separator_calls=stem_cache.calls, separator_seconds=stem_cache.seconds,
                n_train=2,n_dev_fit=2,quality_metrics_computed=0)


def main_round2_smoke(spec, files):
    working = Path.cwd()
    mounts = working.parent / 'input'
    if working.name != 'working' or working.parent.name != 'kaggle' or not mounts.is_dir():
        raise RuntimeError('Native smoke runs on Kaggle')
    feature_smoke = spec.get('smoke_kind') == 'feature_matching'
    root=working/('iad-feature-smoke' if feature_smoke else 'iad-round2-smoke')
    root.mkdir()
    start=time.monotonic()
    stage='bootstrap'
    try:
        code=working/'iad-code'
        for name, body in files.items():
            path=code/name
            if not path.resolve().is_relative_to(code.resolve()) or hashlib.sha256(body.encode()).hexdigest()!=spec['embedded_hashes'][name]:
                raise ValueError('Invalid embedded source')
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(body)
        sys.path.insert(0,str(code))
        k0_wheel_runtime(spec)
        import torch
        import unittest
        from iad.data import assert_source_disjoint, load_manifest
        from iad.train import load_vae
        from bind_latent_release import bind_manifest
        if feature_smoke:
            from test_feature_matching_v34 import PerceptualOption as tests
        else:
            from test_round2_method import RoundTwo as tests
        torch.set_num_threads(min(4, max(1, os.cpu_count() or 1)))
        unit=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(tests))
        if not unit.wasSuccessful():
            raise RuntimeError('Round-two unit tests failed')
        with tempfile.TemporaryDirectory(prefix='iad-smoke-') as temporary:
            stage='separator runtime'
            if not feature_smoke:
                install_vocal_runtime(spec['separator'], Path(temporary))
            data=spec['c3_data']
            train_path,train_root=bind_manifest(data,files,mounts,working/'iad-inputs')
            dev_path=find_input('c3-v33-latents/result.json',spec['dev_latent']['result_sha256'])
            opts=dict(latent_source='sonic',split_lock_sha256=data['split_lock_sha256'],contract_sha256=data['contract_sha256'])
            train=load_manifest(train_path,data['result_sha256'],'POOL_TRAIN',train_root,**opts)
            dev=load_manifest(dev_path,spec['dev_latent']['result_sha256'],'DEV_FIT',dev_path.parent,**opts)
            assert_source_disjoint(train,dev)
            stage='native mechanics'
            vae_path=find_input('runtime/vae/vae/config.json',spec['vae_config_sha256']).parent
            experiment = run_feature_smoke if feature_smoke else run_ablations
            details=experiment(train,dev,load_vae(vae_path,'cpu'),'cpu')
            result=dict(status='COMPLETE_FEATURE_SMOKE' if feature_smoke else 'COMPLETE_ROUND2_SMOKE',device='cpu',unit_tests=unit.testsRun,
                        wall_s=time.monotonic()-start,**details)
    except Exception as exc:
        result=dict(status='ERROR',stage=stage,error=str(exc),wall_s=time.monotonic()-start)
        (root/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        raise
    (root/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)
