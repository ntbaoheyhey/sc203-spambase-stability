"""Fail early with durable accelerator evidence before the unchanged trainer."""
import json
from pathlib import Path
import subprocess
import time


def gpu_preflight():
    import torch
    started=time.monotonic()
    output=Path('/')/'kaggle'/'working'/'iad-train'
    output.mkdir(parents=True,exist_ok=True)
    info=dict(torch=torch.__version__,compiled_cuda=torch.version.cuda,
              cuda_available=torch.cuda.is_available(),device_count=torch.cuda.device_count())
    try:
        query=subprocess.run(['nvidia-smi','--query-gpu=name,driver_version,memory.total',
                              '--format=csv,noheader'],capture_output=True,text=True,timeout=15)
        info.update(nvidia_smi_returncode=query.returncode,nvidia_smi=query.stdout.strip(),
                    nvidia_smi_stderr=query.stderr.strip())
    except (FileNotFoundError,subprocess.TimeoutExpired) as error:
        info.update(nvidia_smi_error=type(error).__name__)
    if info['cuda_available']:
        info['devices']=[torch.cuda.get_device_name(i) for i in range(info['device_count'])]
    info['pass']=info['cuda_available'] and info['device_count']==2 and all(
        'T4' in name for name in info.get('devices',[]))
    (output/'gpu_preflight.json').write_text(json.dumps(info,indent=2)+'\n')
    print(json.dumps(dict(event='IAD_GPU_PREFLIGHT',**info)),flush=True)
    if not info['pass']:
        failure=dict(status='ERROR_GPU_ALLOCATION',stage='GPU_PREFLIGHT',
                     error='Expected two visible T4 devices before training',
                     wall_s=time.monotonic()-started,scientific_quality_evaluated=False,
                     train_steps=0)
        (output/'result.json').write_text(json.dumps(failure,indent=2)+'\n')
        raise RuntimeError(failure['error'])

gpu_preflight()
import base64,json,zlib
FILES=json.loads(zlib.decompress(base64.b64decode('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')))
SPEC=json.loads('{"mode": "train", "output_name": "iad-train", "runtime": {"dataset_ref": "sirvesta128/sc203-v25-offline-wheels-20261115", "archive_sha256": "9d2fd976c0eb7c40f5117d591c295579a80a03c248237f1f917d6afd137ce352", "archive_bytes": 25876480, "wheels": [{"package": "transformers", "version": "4.57.1", "filename": "transformers-4.57.1-py3-none-any.whl", "url": "https://files.pythonhosted.org/packages/71/d3/c16c3b3cf7655a67db1144da94b021c200ac1303f82428f2beef6c2e72bb/transformers-4.57.1-py3-none-any.whl", "size": 11990925, "sha256": "b10d05da8fa67dc41644dbbf9bc45a44cb86ae33da6f9295f5fbf5b7890bd267", "upstream_metadata_sha256": "7578836774f9bbc5cc6f048cb49782b566d36843ef7962ba258fde29dc22fe90", "source": "https://pypi.org/pypi/transformers/4.57.1/json"}, {"package": "diffusers", "version": "0.35.1", "filename": "diffusers-0.35.1-py3-none-any.whl", "url": "https://files.pythonhosted.org/packages/06/a7/c53f294f34d9e1584388721b3d7aa024ea1ac46e86d0c302fc3db40ed960/diffusers-0.35.1-py3-none-any.whl", "size": 4121424, "sha256": "fe29ff10200970c7c5934c6488c213e2a77a03dad5e6fa00bbd8e1d04234cb0e", "upstream_metadata_sha256": "081aa046d81b7c1cca567e31e7dce0b05427ae3da34711c3a9061afcda1fd0f0", "source": "https://pypi.org/pypi/diffusers/0.35.1/json"}, {"package": "accelerate", "version": "1.11.0", "filename": "accelerate-1.11.0-py3-none-any.whl", "url": "https://files.pythonhosted.org/packages/77/85/85951bc0f9843e2c10baaa1b6657227056095de08f4d1eea7d8b423a6832/accelerate-1.11.0-py3-none-any.whl", "size": 375777, "sha256": "a628fa6beb069b8e549460fc449135d5bd8d73e7a11fd09f0bc9fc4ace7f06f1", "upstream_metadata_sha256": "7c502da6eb0970a5f09a5a51ee43963eec84bc0961b1c5f74750b42b3d941001", "source": "https://pypi.org/pypi/accelerate/1.11.0/json"}, {"package": "huggingface-hub", "version": "0.36.0", "filename": "huggingface_hub-0.36.0-py3-none-any.whl", "url": "https://files.pythonhosted.org/packages/cb/bd/1a875e0d592d447cbc02805fd3fe0f497714d6a2583f59d14fa9ebad96eb/huggingface_hub-0.36.0-py3-none-any.whl", "size": 566094, "sha256": "7bcc9ad17d5b3f07b57c78e79d527102d08313caa278a641993acddcb894548d", "upstream_metadata_sha256": "43e675d47840ae02ba3507750b371722a11b665861751a47f4475f0488c97f1c", "source": "https://pypi.org/pypi/huggingface-hub/0.36.0/json"}, {"package": "tokenizers", "version": "0.22.1", "filename": "tokenizers-0.22.1-cp39-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64.whl", "url": "https://files.pythonhosted.org/packages/d0/c6/dc3a0db5a6766416c32c034286d7c2d406da1f498e4de04ab1b8959edd00/tokenizers-0.22.1-cp39-abi3-manylinux_2_17_x86_64.manylinux2014_x86_64.whl", "size": 3250221, "sha256": "e2ef6063d7a84994129732b47e7915e8710f27f99f3a3260b8a38fc7ccd083f4", "upstream_metadata_sha256": "5d6fd3c3adcd691247f9aaf656d27cf8e1f092c75ac038e102d48adea74b0f2e", "source": "https://pypi.org/pypi/tokenizers/0.22.1/json"}]}, "embedded_hashes": {"iad/__init__.py": "9cfc4f4eea4530f8a7b7140cbcf8ca6f7b6b7cf279c4cdc757dfff4bd93e8abb", "iad/checkpoint.py": "44753c68d3594370ac72ccb2f8949aa9df0cb82d93ebe477eabec9683bbbac00", "iad/data.py": "2b443534eacf03eebcdfa0fd5977900fb157c69b746d2ea66e00df6f06b6c85b", "iad/losses.py": "c8db3ccc42aeafa9cbd12a9bf587c9f07eb36f733ce8cc95202a993bf5f2a8a3", "iad/model.py": "41900de84922d5de643b5a265d6f75ebd881242aa1a372717e5e2f05e0fb8083", "iad/train.py": "bd59034da1bc9347e24c4e6b2c0b78f92b1cd90aa004735820a07a337e072e50", "test_iad.py": "80907d55061a69dc64610e20e1072d30f309a5e56890e8a04df87c3968ed6b2b"}, "c3_data": {"kernel_ref": "vanthinhh/sc203-c3-v33-stage64-r1", "split": "POOL_TRAIN", "result_path": "outputs/lanes/c2/c3_stage64_v33.json", "result_sha256": "4826f1529c1fc4565b68046d8632eb856c0d8eb6cc3ff66592a06b56f4e13808", "split_lock_sha256": "6ad25f1cb7d886edb7010421208c6a81cb4cdd92bb7aa6b7bfc6f63e1308f571"}, "recipe": {"no_x": false, "latent_source": "oracle", "steps": 400, "frames": 96, "halo_frames": 16, "width": 32, "accumulation": 4, "lr": 0.0001, "seed": 20333, "precision": "fp32", "gradient_checkpointing": true, "disable_cudnn": false, "save_every": 50, "session_seconds": 3420, "run_gpu_hours": 10, "resume": null, "resume_sha256": null, "require_sources": 64, "probe_sources": 8}, "code_commit": "c2e18eb14ba516ceff9942aa42082f7cf0e971a7"}')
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

"""Install the identical pinned wheel bytes already present in the model mount."""
import hashlib
import importlib.metadata as metadata
import json
from pathlib import Path
import subprocess
import sys


def k0_wheel_runtime(spec):
    wheel_pins=spec['runtime']['wheels']
    verified=[];install=[]
    for pin in wheel_pins:
        hits=list((Path('/')/'kaggle'/'input').glob('**/k0-stage/wheels/'+pin['filename']))
        if len(hits)!=1:
            raise RuntimeError('Expected one K0 wheel: '+pin['filename'])
        path=hits[0]
        if (path.stat().st_size!=pin['size']
                or hashlib.sha256(path.read_bytes()).hexdigest()!=pin['sha256']):
            raise ValueError('K0 wheel differs from the shared runtime pin')
        verified.append(dict(filename=pin['filename'],sha256=pin['sha256'],bytes=pin['size']))
        try: version=metadata.version(pin['package'])
        except metadata.PackageNotFoundError: version=None
        if version!=pin['version']:install.append(str(path))
    if install:
        subprocess.run([sys.executable,'-m','pip','install','--quiet','--disable-pip-version-check',
                        '--no-index','--no-deps',*install],check=True)
    for pin in wheel_pins:
        if metadata.version(pin['package'])!=pin['version']:
            raise ValueError('Installed package differs from the common smoke runtime')
    return dict(transport='K0 individual wheels; exact shared wheel hashes; no index',
                verified_wheels=verified,
                packages={name:metadata.version(name) for name in
                          ['torch','numpy','soundfile','safetensors','diffusers','huggingface-hub']})

offline_runtime=k0_wheel_runtime
main(SPEC,FILES)
