"""Pinned CPU evaluation of the precommitted T0 precision pairs on Kaggle."""
import csv
from dataclasses import dataclass
import json
from pathlib import Path
import tempfile
import time


def main(spec):
    import numpy as np
    import soundfile as sf
    from metric_runtime import Metrics, load_pq, checkpoint, sha, FRAMES
    import ablation_metrics
    from runlog import append_run

    started = time.perf_counter()
    assert Path('/kaggle/input').exists(), 'Kaggle-only compute'
    out = Path('t0-score'); out.mkdir(exist_ok=False)
    for name, digest in spec['source_hashes'].items():
        assert sha(name) == digest, 'Pinned code changed: '+name
    candidates = [p for p in Path('/kaggle/input').rglob('t0/result.json')
                  if sha(p) == spec['t0_result_sha256']]
    assert len(candidates) == 1
    t0root = candidates[0].parent
    generated = json.loads(candidates[0].read_text())
    assert generated['parity_pass'] and generated['precision_audio_pairs'] == 64
    outputs = {r['path']:r['sha256'] for r in generated['outputs']}
    items = spec['items']
    assert len(items) == 64 and len({r['source_id'] for r in items}) == 64
    clean = {}
    for p in Path('/kaggle/input').rglob('fgd-audio/result.json'):
        if sha(p) not in spec['audio_result_hashes']:
            continue
        summary = json.loads(p.read_text())
        assert summary['status'] == 'COMPLETE_VERIFIED_TRAIN_AUDIO'
        for row in summary['rows']:
            if row['id'] in {r['id'] for r in items}:
                assert row['official_split'] == 'train'
                path = p.parent/row['id']/'C-pcm16.wav'
                assert sha(path) == row['hashes']['C']['pcm16_wav_sha256']
                clean[row['id']] = path
    assert set(clean) == {r['id'] for r in items}

    engine = Metrics(spec, learned=False)
    engine.pq = load_pq(checkpoint(next(p for p in spec['metric_pins'] if 'audiobox' in p['repo'])))
    extra = ablation_metrics.Extras(engine, spec)
    # Original ViSQOL calculation, scratch transport only; no new seal files.
    def scratch(_root, _request, calculate):
        with tempfile.TemporaryDirectory(prefix='v25-visqol-', dir='/kaggle/temp') as folder:
            return calculate(Path(folder))
    ablation_metrics.sealed = scratch

    @dataclass
    class EvalConfig:
        mode: str
        persistent: bool = True
        two_gpu: bool = True
        vae_fp16: bool = False
        amp: bool = False
        skip_redundant: bool = True
        steps: int = 10
        solver: str = 'Euler'
        guidance: float = 1.
        seed: int = 0
        vae_mode: str = 'mode'
        prompt_mode: str = 'given'
        input_gain: str = 'none'
        clamp: bool = True
        stitch: str = 'official'

    def bootstrap(delta):
        rng = np.random.default_rng(20261115)
        draws = rng.integers(0, len(delta), size=(10000, len(delta)))
        means = delta[draws].mean(axis=1)
        return dict(mean=float(delta.mean()), ci95=np.quantile(means,[.025,.975]).tolist())
    assert bootstrap(np.ones(64)) == dict(mean=1.,ci95=[1.,1.])
    rows = []
    for item in items:
        sid = item['id']; record = dict(item_id=sid, source_id=item['source_id'], split='train')
        c, sr = sf.read(clean[sid],dtype='float64',always_2d=True)
        assert sr == 44100 and c.shape == (1323000,2)
        c = c[:FRAMES]
        with tempfile.TemporaryDirectory(prefix='v25-score-',dir='/kaggle/temp') as folder:
            folder = Path(folder); reference = folder/'C.wav'
            sf.write(reference,c,44100,subtype='FLOAT')
            for mode in ['EXACT','APPROX']:
                start = time.perf_counter()
                path = t0root/'audio'/sid/(mode+'.wav')
                assert sha(path) == outputs['t0/audio/'+sid+'/'+mode+'.wav']
                wave, rate = sf.read(path,dtype='float64',always_2d=True)
                assert rate == 44100 and wave.shape == (1323000,2) and np.isfinite(wave).all()
                assert np.all(wave[FRAMES:] == 0), 'Expected recorded right-pad silence'
                wave = wave[:FRAMES]; transport = folder/(mode+'.wav')
                sf.write(transport,wave,44100,subtype='FLOAT')
                scalars = engine.ns['scalar'](wave,c,[])
                local = engine.ns['paired_metrics'](wave.T,c.T)
                pq = float(engine.pq.forward([dict(path=str(transport))])[0]['PQ'])
                visqol = extra.visqol(transport,reference)
                scores = dict(mel_ssim=scalars['ssim'],kl_x1000=scalars['kl_x1000'],pq=pq,
                    visqol=visqol['value'],si_sdr_local=local['si_sdr'],lsd_local=local['lsd'])
                assert all(v is not None and np.isfinite(v) for v in scores.values())
                record[mode] = scores
                config = EvalConfig(mode,vae_fp16=mode=='APPROX',amp=mode=='APPROX')
                append_run(out/'RUN_REGISTRY.csv',spec,config,
                    dict(item,outputs_ref=spec['input_kernel_ref']),time.perf_counter()-start,
                    dict(operation='scoring',evaluator='pinned_cpu_fp32',scoring_gpu_h=0,
                         valid_frames=FRAMES,trim_frames=2040,metric_binding=engine.binding))
        rows.append(record)
        with (out/'per_item.jsonl').open('a') as stream:
            stream.write(json.dumps(record,allow_nan=False)+'\n')
        print(json.dumps(dict(completed=len(rows),expected=64)),flush=True)
    summary = {}
    for key in rows[0]['EXACT']:
        a=np.array([r['APPROX'][key] for r in rows]);e=np.array([r['EXACT'][key] for r in rows])
        summary[key] = dict(exact_mean=float(e.mean()),approx_mean=float(a.mean()),
                            approx_minus_exact=bootstrap(a-e))
    # Scoring uses CPU only. Inference flags identify the parent waveform arm.
    with (out/'RUN_REGISTRY.csv').open() as stream:
        reader=csv.DictReader(stream);fields=reader.fieldnames;registry=list(reader)
    for row in registry:
        row['gpu_h']='0';row['metrics_ref']=spec['kernel_ref']+'/t0-score/per_item.jsonl'
    with (out/'RUN_REGISTRY.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(registry)
    result=dict(status='COMPLETE_PINNED_PRECISION_SCORE',n_sources=64,n_pairs=64,
        support_frames=FRAMES,summary=summary,bootstrap=dict(unit='source',paired=True,seed=20261115,n=10000),
        evaluator='unchanged pinned CPU FP32 functions; original ViSQOL binary/transport',
        metric_binding=engine.binding,wall_s=time.perf_counter()-started,gpu_h=0,
        training_steps=0,method_runs=0,source_hashes=spec['source_hashes'])
    (out/'result.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps(dict(status=result['status'],n_pairs=64,wall_s=result['wall_s'])),flush=True)
