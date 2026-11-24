import base64,json,zlib
FILES=json.loads(zlib.decompress(base64.b64decode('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')))
SPEC=json.loads('{"mode": "mechanics", "output_name": "iad-mechanics", "runtime": {"dataset_ref": "sirvesta128/sc203-v25-offline-wheels-20261115", "archive_sha256": "9d2fd976c0eb7c40f5117d591c295579a80a03c248237f1f917d6afd137ce352", "archive_bytes": 25876480, "wheels": [{"package": "transformers", "version": "4.57.1", "filename": "transformers-4.57.1-py3-none-any.whl", "url": "https://files.pythonhosted.org/packages/71/d3/c16c3b3cf7655a67db1144da94b021c200ac1303f82428f2beef6c2e72bb/transformers-4.57.1-py3-none-any.whl", "size": 11990925, "sha256": "b10d05da8fa67dc41644dbbf9bc45a44cb86ae33da6f9295f5fbf5b7890bd267", "upstream_metadata_sha256": "7578836774f9bbc5cc6f048cb49782b566d36843ef7962ba258fde29dc22fe90", "source": "https://pypi.org/pypi/transformers/4.57.1/json"}, {"package": "diffusers", "version": "0.35.1", "filename": "diffusers-0.35.1-py3-none-any.whl", "url": "https://files.pythonhosted.org/packages/06/a7/c53f294f34d9e1584388721b3d7aa024ea1ac46e86d0c302fc3db40ed960/diffusers-0.35.1-py3-none-any.whl", "size": 4121424, "sha256": "fe29ff10200970c7c5934c6488c213e2a77a03dad5e6fa00bbd8e1d04234cb0e", "upstream_metadata_sha256": "081aa046d81b7c1cca567e31e7dce0b05427ae3da34711c3a9061afcda1fd0f0", "source": "https://pypi.org/pypi/diffusers/0.35.1/json"}, {"package": "accelerate", "version": "1.11.0", "filename": "accelerate-1.11.0-py3-none-any.whl", "url": "https://files.pythonhosted.org/packages/77/85/85951bc0f9843e2c10baaa1b6657227056095de08f4d1eea7d8b423a6832/accelerate-1.11.0-py3-none-any.whl", "size": 375777, "sha256": "a628fa6beb069b8e549460fc449135d5bd8d73e7a11fd09f0bc9fc4ace7f06f1", "upstream_metadata_sha256": "7c502da6eb0970a5f09a5a51ee43963eec84bc0961b1c5f74750b42b3d941001", "source": "https://pypi.org/pypi/accelerate/1.11.0/json"}, {"package": "huggingface-hub", "version": "0.36.0", "filename": "huggingface_hub-0.36.0-py3-none-any.whl", "url": "https://files.pythonhosted.org/packages/cb/bd/1a875e0d592d447cbc02805fd3fe0f497714d6a2583f59d14fa9ebad96eb/huggingface_hub-0.36.0-py3-none-any.whl", "size": 566094, "sha256": "7bcc9ad17d5b3f07b57c78e79d527102d08313caa278a641993acddcb894548d", "upstream_metadata_sha256": "43e675d47840ae02ba3507750b371722a11b665861751a47f4475f0488c97f1c", "source": "https://pypi.org/pypi/huggingface-hub/0.36.0/json"}, {"package": "tokenizers", "version": "0.22.1", "filename": "tokenizers-0.22.1-cp39-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64.whl", "url": "https://files.pythonhosted.org/packages/d0/c6/dc3a0db5a6766416c32c034286d7c2d406da1f498e4de04ab1b8959edd00/tokenizers-0.22.1-cp39-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64.whl", "size": 3250221, "sha256": "e2ef6063d7a84994129732b47e7915e8710f27f99f3a3260b8a38fc7ccd083f4", "upstream_metadata_sha256": "5d6fd3c3adcd691247f9aaf656d27cf8e1f092c75ac038e102d48adea74b0f2e", "source": "https://pypi.org/pypi/tokenizers/0.22.1/json"}]}, "embedded_hashes": {"iad/__init__.py": "9cfc4f4eea4530f8a7b7140cbcf8ca6f7b6b7cf279c4cdc757dfff4bd93e8abb", "iad/checkpoint.py": "44753c68d3594370ac72ccb2f8949aa9df0cb82d93ebe477eabec9683bbbac00", "iad/data.py": "2b443534eacf03eebcdfa0fd5977900fb157c69b746d2ea66e00df6f06b6c85b", "iad/losses.py": "c8db3ccc42aeafa9cbd12a9bf587c9f07eb36f733ce8cc95202a993bf5f2a8a3", "iad/model.py": "41900de84922d5de643b5a265d6f75ebd881242aa1a372717e5e2f05e0fb8083", "iad/train.py": "d33197d0c7cf63fedeb677b1cdc13f49cfcf6fffc05f1b464863972ab7b96948", "test_iad.py": "80907d55061a69dc64610e20e1072d30f309a5e56890e8a04df87c3968ed6b2b"}}')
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
        torch.backends.cuda.matmul.allow_tf32=False
        torch.backends.cudnn.allow_tf32=False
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

main(SPEC,FILES)
