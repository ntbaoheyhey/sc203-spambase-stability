"""Freeze public-codec implementations/weights before train-only roundtrips."""
import hashlib
import json
from pathlib import Path
from pack_job import pack, BASE


def main():
    inventory=json.loads((BASE.parent/'v20c/codec-public-inventory.json').read_text())
    manifest=BASE.parent/'v20c/ablation-manifest.json';data=json.loads(manifest.read_text())
    names={'stabilityai/SAME-L':'SAME-L','descript/dac_44khz':'DAC-44k','facebook/encodec_48khz':'EnCodec-48k'}
    codecs=[]
    for model in inventory:
        if 'repo' not in model:continue
        assert model['private'] is False and model['gated'] is False
        files=[]
        for f in model['files']:
            if f['rfilename'] in ('config.json','model_config.json','preprocessor_config.json','model.safetensors'):
                files.append(dict(filename=f['rfilename'],sha256=f.get('sha256') or f['lfs']['sha256']))
        codecs.append(dict(name=names[model['repo']],repo=model['repo'],revision=model['revision'],files=files))
    files={p:'scripts/v20/'+p for p in ('kaggle_runtime.py','codec_comparison.py','generation_worker.py')}
    base=Path('.qa/v20c-stable-audio-3')
    for p in sorted((base/'stable_audio_3').rglob('*.py')):files[str(p.relative_to(base))]=str(p)
    hashes={p:hashlib.sha256(Path(src).read_bytes()).hexdigest() for p,src in files.items()}
    for i,account in enumerate(('aajayagh','lquangnhtt'),1):
        rows=[r for r in data['rows'] if r['role']=='dev-'+str(i)]
        assert len({r['source_id'] for r in rows})==20
        spec=dict(rows=rows,codecs=codecs,source_hashes=hashes,
            same_implementation_commit='790793b89ddceea612be9ce42ff6830d18f6fa57',
            manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest())
        print(pack('codec-comparison-'+str(i),account,files,
            'from kaggle_runtime import configure\nconfigure()\nfrom codec_comparison import main\nmain(bundle["spec"])',
            spec,gpu=True,timeout=7200,kernels=[account+'/sc203-v20-inputs-'+str(i)+'-headerfix-20261110']))


if __name__=='__main__':main()
