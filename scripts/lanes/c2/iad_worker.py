"""Kaggle worker for IAD mechanics and the real TRAIN smoke; inputs are embedded pins."""
import hashlib
import importlib.metadata as metadata
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import time


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def offline_runtime(spec):
    pins = spec['runtime']
    candidates = list((Path('/')/'kaggle'/'input').rglob('offline-wheels.bin'))
    assert len(candidates) == 1, 'Expected one pinned offline wheel archive'
    archive = candidates[0]
    assert archive.stat().st_size == pins['archive_bytes'] and digest(archive) == pins['archive_sha256']
    destination = Path.cwd()/'iad-wheels'; destination.mkdir(exist_ok=True)
    files = {row['filename']:row for row in pins['wheels']}
    with tarfile.open(archive) as tar:
        members = {item.name:item for item in tar.getmembers()}
        for name, row in files.items():
            item = members[name]
            assert item.isfile() and item.size == row['size'] and Path(name).name == name
            path = destination/name
            with tar.extractfile(item) as source, path.open('wb') as target:
                target.write(source.read())
            assert digest(path) == row['sha256']
    install = []
    for row in files.values():
        try:
            installed = metadata.version(row['package'])
        except metadata.PackageNotFoundError:
            installed = None
        if installed != row['version']:
            install.append(str(destination/row['filename']))
    if install:
        subprocess.run([sys.executable,'-m','pip','install','--quiet','--disable-pip-version-check',
                        '--no-index','--no-deps',*install],check=True)
    for row in files.values():
        assert metadata.version(row['package']) == row['version']
    return dict(transport='hash-verified offline wheels; no index',
                archive_sha256=pins['archive_sha256'],
                packages={name:metadata.version(name) for name in
                          ['torch','numpy','soundfile','safetensors','diffusers','huggingface-hub']})


def mechanics(code, device='cpu'):
    import torch
    from iad.train import load_vae
    from iad.model import IADDecoder
    module_spec = importlib.util.spec_from_file_location('test_iad',code/'test_iad.py')
    tests = importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(tests)
    rows = tests.run_all()
    if (code/'test_iad_render.py').exists():
        render_spec=importlib.util.spec_from_file_location('test_iad_render',code/'test_iad_render.py')
        render_tests=importlib.util.module_from_spec(render_spec);render_spec.loader.exec_module(render_tests)
        rows.extend(render_tests.run_all())
    candidates = list((Path('/')/'kaggle'/'input').glob('**/runtime/vae/vae/config.json'))
    assert len(candidates) == 1, {'vae_config_mounts':len(candidates)}
    vae = load_vae(candidates[0].parent, device)
    model = IADDecoder(vae).to(device).eval()
    torch.manual_seed(20333)
    with torch.no_grad():
        z = torch.randn(1,64,4,device=device)*0.1
        x = torch.randn(1,2,4*model.hop,device=device)*0.05
        baseline = vae.decoder(z)
        zero_error = float((model(z,x)-baseline).abs().max())
        for adapter in model.adapters:
            adapter.out.weight.fill_(1e-5)
        off_error = float((model(z,None,w=0)-baseline).abs().max())
        changed = model(z,x,w=0.5)
        full = dict(pass_=zero_error<=1e-6 and off_error<=1e-6
                    and changed.shape==baseline.shape and bool(torch.isfinite(changed).all()),
                    architecture=model.architecture(),zero_max_abs=zero_error,
                    w0_after_update_max_abs=off_error,output_shape=list(baseline.shape),
                    synthetic_inputs=True,config_sha256=digest(candidates[0]))
    del model,vae
    if device != 'cpu':
        torch.cuda.empty_cache()
    return dict(all_pass=all(r['pass'] for r in rows) and full['pass_'],tests=rows,full_vae=full),candidates[0].parent


def main(spec, files):
    working = Path('/')/'kaggle'/'working'
    assert working.is_dir(), 'Kaggle only'
    started = time.monotonic()
    out = working/spec['output_name']; out.mkdir(exist_ok=True)
    code = working/'iad-code'; code.mkdir(exist_ok=True)
    stage = 'SOURCE_SETUP'
    try:
        for name,body in files.items():
            relative = Path(name)
            assert not relative.is_absolute() and '..' not in relative.parts
            assert hashlib.sha256(body.encode()).hexdigest() == spec['embedded_hashes'][name]
            path = code/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(body)
        sys.path.insert(0,str(code))
        stage = 'OFFLINE_RUNTIME'
        runtime = offline_runtime(spec)
        (out/'runtime.json').write_text(json.dumps(runtime,indent=2)+'\n')
        import torch
        torch.set_num_threads(2)
        torch.backends.cuda.matmul.allow_tf32=True
        torch.backends.cudnn.allow_tf32=True
        stage = 'MECHANICS'
        proof,vae_dir = mechanics(code, 'cuda:0' if spec['mode']=='train' else 'cpu')
        (out/'mechanics.json').write_text(json.dumps(proof,indent=2)+'\n')
        assert proof['all_pass'], 'Inspect retained mechanics.json'
        if spec['mode'] == 'mechanics':
            result = dict(status='COMPLETE_IAD_MECHANICS',**proof,runtime=runtime,
                          wall_s=time.monotonic()-started,gpu_hours=0,scientific_compute=False,
                          real_train_sources=0,train_200_step_smoke_complete=False,dev_fit_metrics=None)
        else:
            from argparse import Namespace
            from iad.train import train
            stage = 'TRAIN'
            data = spec['c3_data']
            matches = [p for p in (Path('/')/'kaggle'/'input').rglob('c3-v33-waveforms/result.json')
                       if digest(p)==data['result_sha256']]
            assert len(matches)==1, 'Exact C3 waveform release not mounted'
            args = dict(spec['recipe'],manifest=str(matches[0]),manifest_sha256=data['result_sha256'],
                        split_lock_sha256=data['split_lock_sha256'],data_root=str(matches[0].parent),
                        vae_dir=str(vae_dir),output=str(out),code_commit=spec['code_commit'])
            result = train(Namespace(**args))
            result['wall_worker_seconds']=time.monotonic()-started
            result['runtime']=runtime
        (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps(result),flush=True)
    except Exception as error:
        failure = dict(status='ERROR',stage=stage,error_type=type(error).__name__,
                       error=str(error),wall_s=time.monotonic()-started,
                       scientific_quality_evaluated=False)
        (out/'failure.json').write_text(json.dumps(failure,indent=2)+'\n')
        if not (out/'result.json').exists():
            (out/'result.json').write_text(json.dumps(failure,indent=2)+'\n')
        print(json.dumps(failure),flush=True)
        raise
