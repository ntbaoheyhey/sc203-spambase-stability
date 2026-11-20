"""Fixed TRAIN CLAP controls and source-exact wrapper parity; Kaggle only."""
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import time
import urllib.request


def sha(path):
    digest=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for part in iter(lambda:stream.read(1048576),b''):digest.update(part)
    return digest.hexdigest()


def main(spec):
    assert (Path('/')/'kaggle/input').is_dir()
    started=time.perf_counter()
    for name,digest in spec['source_hashes'].items():assert sha(name)==digest
    from src.lanes.c4.eval.c1_runtime import materialize
    materialize(json.loads(Path('src/lanes/c4/eval/c1_sources.json').read_text()),Path.cwd())
    from offline_bootstrap_worker import main as bootstrap
    bootstrap(spec['offline_bootstrap'])
    import numpy as np
    import torch
    import soundfile as sf
    from src.lanes.c4.eval.msr import at_48khz
    from src.lanes.c4.eval.msr_clap import MsrClap,cohort_fad
    torch.set_num_threads(2);torch.manual_seed(0)
    out=Path('c4-msr-clap');out.mkdir(exist_ok=False)
    model_root=out/'model';model_root.mkdir()
    pin=json.loads(Path('src/lanes/c4/eval/msr_clap_pin.json').read_text())
    for row in pin['files']:
        target=model_root/row['filename']
        url='https://huggingface.co/'+pin['repo']+'/resolve/'+pin['revision']+'/'+row['filename']
        with urllib.request.urlopen(url,timeout=120) as response,target.open('xb') as stream:
            size=0
            while chunk:=response.read(1048576):
                size+=len(chunk);assert size<=row['bytes'];stream.write(chunk)
        assert target.stat().st_size==row['bytes'] and sha(target)==row['sha256']
    metric=MsrClap(model_root)
    setup_s=time.perf_counter()-started
    reference=[];candidate=[];tests={};observations={}
    for position,entry in enumerate(spec['entries']):
        sid=entry['source_id'];assert entry['official_split']=='train'
        for arm,rows in [('C',reference),('X',candidate)]:
            wave_pin=entry['arms'][arm]
            hits=[p for p in (Path('/')/'kaggle/input').rglob(wave_pin['path'])
                  if p.is_file() and sha(p)==wave_pin['sha256']]
            assert len(hits)==1
            wave,rate=sf.read(hits[0],dtype='float32',always_2d=True)
            assert rate==44100 and wave.shape==(wave_pin['frames'],2) and np.isfinite(wave).all()
            audio=wave[:1320960].T.copy()
            embedded=metric.embed(audio,rate,sid);rows.extend(embedded)
            if position==0 and arm=='C':
                repeated=metric.embed(audio,rate,sid)
                tests['deterministic_embedding']=embedded==repeated
                temp=out/'parity-input-48k.wav'
                sf.write(temp,at_48khz(audio,rate).numpy().T,48000,subtype='FLOAT')
                official=metric.official_embedding(temp,sid)
                ours=np.asarray([r['embedding'] for r in embedded])
                error=float(np.max(np.abs(ours-official))) if official.shape==ours.shape else None
                tests['official_function_parity']=error is not None and error<=1e-6
                observations['max_official_embedding_absolute_error']=error
    self_fad=cohort_fad(reference,reference);between=cohort_fad(reference,candidate)
    tests['self_fad_noise_floor']=self_fad['status']=='VALID' and abs(self_fad['value'])<=1e-4
    tests['paired_cohort_finite']=between['status']=='VALID' and bool(np.isfinite(between['value']))
    tests['single_stereo_clip_excluded']=cohort_fad(reference[:2],reference[:2])['status']=='INSUFFICIENT_COHORT'
    for name,ref,pred in [('missing_channel',reference,candidate[:-1]),
                          ('duplicate_channel',reference+[reference[0]],candidate+[candidate[0]])]:
        try:cohort_fad(ref,pred)
        except ValueError:tests[name+'_rejected']=True
        else:tests[name+'_rejected']=False
    passed=all(tests.values())
    assert all(type(value) is bool for value in tests.values()), 'Controls must serialize as JSON booleans'
    (out/'embeddings.json').write_text(json.dumps(dict(reference=reference,candidate=candidate))+'\n')
    receipt=dict(status='COMPLETE_C4_MSR_CLAP' if passed else 'FAIL_C4_MSR_CLAP',all_pass=passed,
        tests=tests,observations=observations,self_fad=self_fad,train_diagnostic_fad=between,
        source_hashes=spec['source_hashes'],source_ids=spec['source_ids'],model_pin=pin,
        embedding_sha256=sha(out/'embeddings.json'),setup_s=setup_s,wall_s=time.perf_counter()-started,
        gpu_h=0,device='cpu',python=platform.python_version(),
        packages={n:importlib.metadata.version(n) for n in ['torch','torchaudio','numpy','scipy','transformers']},
        scientific_gate=False,training_steps=0,official_split='train',
        limitations=['Two-source FAD is only a runtime control, not a reliable quality estimate',
                    'Paired deterministic crop seed is a declared C4 policy; published MSR parity unknown',
                    'This CLAP representation differs from C1 lukewys/laion_clap'])
    (out/'result.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n')
    assert passed,'CLAP controls failed; do not admit metric'
