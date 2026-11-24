"""Source/asset-bound TRAIN CLI feasibility; no metrics or quality selection."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1048576),b''):
            digest.update(block)
    return digest.hexdigest()


def mounted(relative, digest):
    hits = [p for p in (Path('/')/'kaggle/input').rglob(relative) if p.is_file() and sha(p)==digest]
    assert len(hits)==1, 'Required fixed input is not uniquely mounted'
    return hits[0]


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    started = time.perf_counter()
    os.environ['CUDA_VISIBLE_DEVICES'] = '0'
    for name,digest in spec['source_hashes'].items():
        assert sha(name)==digest
    from src.lanes.c4.eval.c1_runtime import materialize
    bundle = json.loads(Path('src/lanes/c4/eval/c1_sources.json').read_text())
    materialize(bundle, Path.cwd())
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    import numpy as np
    import soundfile as sf
    pin = json.loads(Path('src/lanes/c4/baselines/sonicmaster_pins.json').read_text())
    binding = json.loads(Path('outputs/lanes/c4/provenance/sonicmaster_cli_source_binding.json').read_text())
    for row in binding['files']:
        if row['arm']==spec['arm']:
            assert sha(row['path'])==row['sha256']
    stage = mounted('fresh-stage/result.json',spec['stage_sha256'])
    stage_data = json.loads(stage.read_text())
    assert stage_data['item']=='k1plus'
    entries = [r for r in stage_data['rows'] if r['source_id'] in spec['source_ids']]
    assert [r['source_id'] for r in entries]==spec['source_ids']
    assert all(r['official_split']=='train' for r in entries)
    assert [{k:r[k] for k in ['source_id','id','prompt','X_file','X_sha256']} for r in entries]==spec['input_binding']
    runtime = mounted('k0-stage/result.json',spec['runtime_sha256']).parent
    # Select assets only; historical item identities in the runtime receipt are unused.
    assets = json.loads((runtime/'result.json').read_text())['assets']
    expected = {r['sha256']:r for r in pin['assets']['files']}
    verified = {}
    for row in assets:
        assert not Path(row['path']).is_absolute() and '..' not in Path(row['path']).parts
        assert row['sha256'] in expected
        path = runtime/row['path']
        assert path.stat().st_size==row['bytes']==expected[row['sha256']]['bytes']
        assert sha(path)==row['sha256']
        verified[row['sha256']] = path
    cache = Path('c4-sonicmaster-hub-cache').resolve()
    from huggingface_hub import try_to_load_from_cache
    for role in ['text','vae']:
        model = pin['assets']['models'][role]
        root = cache/('models--'+model['repo'].replace('/','--'))
        snapshot = root/'snapshots'/model['revision']
        for digest,path in verified.items():
            item = expected[digest]
            if item['role']!=role:
                continue
            target = snapshot/item['path'];target.parent.mkdir(parents=True,exist_ok=True)
            if target.is_symlink():
                assert target.resolve()==path.resolve()
            else:
                target.symlink_to(path.resolve())
        (root/'refs').mkdir(parents=True,exist_ok=True)
        (root/'refs/main').write_text(model['revision'])
        for digest,path in verified.items():
            item = expected[digest]
            if item['role']==role:
                resolved = try_to_load_from_cache(model['repo'],item['path'],revision='main',cache_dir=str(cache))
                assert isinstance(resolved,str) and Path(resolved).resolve()==path.resolve()
    checkpoint = next(verified[d] for d,item in expected.items()
                      if item['role']=='sonicmaster' and item['path']=='model.safetensors')
    env = dict(os.environ, HF_HUB_CACHE=str(cache), HUGGINGFACE_HUB_CACHE=str(cache),
               HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_DATASETS_OFFLINE='1',
               PYTHONDONTWRITEBYTECODE='1')
    for key in ['HF_TOKEN','HUGGINGFACE_TOKEN','HUGGINGFACEHUB_API_TOKEN']:
        env.pop(key,None)
    out = Path('c4-sonicmaster-cli');out.mkdir(exist_ok=False)
    rows = []
    setup_s = time.perf_counter()-started
    cli = Path('src/lanes/c4/baselines/vendor/sonicmaster')/spec['arm']/'infer_single.py'
    observer = Path('scripts/lanes/c4/sonicmaster_cli_observer.py')
    for entry in entries:
        source = stage.parent/entry['X_file'];assert sha(source)==entry['X_sha256']
        info = sf.info(source);assert info.frames==1323000 and info.samplerate==44100 and info.channels==2
        output = out/(entry['source_id']+'-'+spec['arm']+'.wav')
        observation = out/(entry['source_id']+'-observation.json')
        log = out/(entry['source_id']+'-cli.log')
        command = [sys.executable,str(observer),'--cli',str(cli),'--observation',str(observation),'--',
                   '--ckpt',str(checkpoint),'--input',str(source),'--prompt',entry['prompt'],'--output',str(output)]
        with log.open('w') as stream:
            process = subprocess.run(command,env=env,stdout=stream,stderr=subprocess.STDOUT)
        row = dict(source_id=entry['source_id'],input_sha256=entry['X_sha256'],input_frames=info.frames,
            prompt=entry['prompt'],exit_code=process.returncode,log=log.name,output_exists=output.is_file())
        row['observation'] = json.loads(observation.read_text()) if observation.is_file() else None
        passed = process.returncode==0 and row['observation'] is not None and row['observation']['status']=='COMPLETE'
        if output.is_file():
            audio,sr = sf.read(output,dtype='float32',always_2d=True);output_info = sf.info(output)
            finite = bool(np.isfinite(audio).all())
            support = len(audio)==1323000 if spec['arm']=='SM5' else len(audio)>=1323000
            row['output'] = dict(path=output.name,sha256=sha(output),frames=len(audio),sample_rate=sr,
                channels=audio.shape[1],subtype=output_info.subtype,finite=finite,
                exact_input_length=len(audio)==1323000,length_policy_pass=support)
            passed = passed and finite and support and sr==44100 and audio.shape[1]==2
        else:
            passed = False
        row['passed'] = bool(passed);rows.append(row)
        print('C4_SONICMASTER_CLI',spec['arm'],entry['source_id'],bool(passed),flush=True)
        if not passed:
            break
    passed = len(rows)==len(entries) and all(r['passed'] for r in rows)
    result = dict(status='COMPLETE_C4_SONICMASTER_CLI' if passed else 'FAIL_C4_SONICMASTER_CLI',
        all_pass=passed,source_hashes=spec['source_hashes'],arm=spec['arm'],source_commit=pin['code_commits'][spec['arm']],
        rows=rows,expected_source_ids=spec['source_ids'],source_binding_sha256=sha('outputs/lanes/c4/provenance/sonicmaster_cli_source_binding.json'),
        assets=[dict(sha256=d,role=expected[d]['role'],path=expected[d]['path']) for d in verified],
        model_revisions=pin['assets']['models'],default_policy=pin['defaults_common'],
        stage_sha256=spec['stage_sha256'],runtime_sha256=spec['runtime_sha256'],setup_s=setup_s,
        wall_s=time.perf_counter()-started,gpu_h=None,used_gpus=1,
        gpu_hours_scope='Reservation duration unavailable; CLI elapsed is not attributable session GPU-hours',
        official_split='train',metric_calls=0,training_steps=0,quality_selection=False,
        author_benchmark_reproduction='NOT_VALIDATED',adapter_waveform_parity='NOT_VALIDATED',
        author_environment_reproduced=False,
        scope='Unchanged upstream CLI source with observation wrapper and pinned offline assets/runtime')
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    assert passed, 'Original CLI feasibility failed; preserve this attempt'
