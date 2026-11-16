"""Owner-local byte and header audit of sealed W5 assets, without decoding."""
import csv
import hashlib
import json
from pathlib import Path
import time
from types import SimpleNamespace


def sha(path):
    digest=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):digest.update(block)
    return digest.hexdigest()


def main(spec):
    assert Path('/kaggle/input').exists()
    import soundfile as sf
    from runlog import append_run,FIELDS
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    out=Path('w5-input-audit');out.mkdir();start=time.monotonic()
    cfg=SimpleNamespace(mode='W5_INPUT_SHA_HEADER_AUDIT',persistent=False,two_gpu=False,vae_fp16=False,
        amp=False,skip_redundant=True,steps=0,solver='none',guidance=1.,seed=20261116,
        vae_mode='none',prompt_mode='none',input_gain='none',clamp=False,stitch='none')
    checked=[]
    for pin in spec['pins']:
        began=time.monotonic();relative=Path(pin['path'])
        assert not relative.is_absolute() and '..' not in relative.parts
        assert pin['kernel_ref'].startswith(spec['account']+'/sc203-')
        paths=list(Path('/kaggle/input').rglob(str(relative)))
        assert len(paths)==1,'Missing or ambiguous sealed path: '+pin['path']
        path=paths[0];assert path.is_file()
        actual=sha(path)
        assert actual==pin['sha256'],'Waveform SHA mismatch: '+pin['path']
        header=sf.info(path)
        assert header.samplerate==44100 and header.channels==2 and header.frames==pin['frames']
        assert header.format in ['WAV','WAVEX','RF64']
        record=dict(kernel_ref=pin['kernel_ref'],path=pin['path'],sha256=actual,bytes=path.stat().st_size,
            frames=header.frames,sample_rate=header.samplerate,channels=header.channels,format=header.format,
            subtype=header.subtype,bindings=pin['bindings'],status='SHA_HEADER_VERIFIED',decoded_samples=0)
        checked.append(record)
        with (out/'files.jsonl').open('a') as stream:stream.write(json.dumps(record,sort_keys=True)+'\n')
        append_run(out/'RUN_REGISTRY.csv',spec,cfg,
            dict(id=pin['kernel_ref']+'/'+pin['path'],source_id=pin['source_id'],official_split='train'),
            time.monotonic()-began,dict(operation='W5_sealed_asset_sha_header',sha256=actual,
                bindings_sha256=spec['bindings_sha256'],decoded_samples=0,model_calls=0,metric_calls=0))
        if len(checked)%100==0:print('W5_INPUT_VERIFIED',len(checked),len(spec['pins']),flush=True)
    assert len(checked)==len(spec['pins'])
    with (out/'RUN_REGISTRY.csv').open() as stream:rows=list(csv.DictReader(stream))
    for row in rows:row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/w5-input-audit/files.jsonl'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    result=dict(status='COMPLETE_W5_INPUT_AUDIT',owner=spec['account'],n_files=len(checked),
        n_bindings=sum(len(r['bindings']) for r in checked),total_bytes=sum(r['bytes'] for r in checked),
        files_sha256=sha(out/'files.jsonl'),bindings_sha256=spec['bindings_sha256'],
        inventory_sha256=spec['inventory_sha256'],soundfile_version=sf.__version__,
        libsndfile_version=sf.__libsndfile_version__,wall_s=time.monotonic()-start,gpu_h=0,
        official_split='train',reserve_accessed=False,decoded_samples=0,metric_calls=0,model_calls=0,
        labels_produced=0,finite_samples_verified=False,threshold_fitting=False,method_selection=False)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)
