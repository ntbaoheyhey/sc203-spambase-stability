"""Inference only. One fixed D3 panel, one visible T4 per source process."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time

RESULT = Path('c4-v35-d3/result.json')
ARMS = ('SEP_SM', 'SEP_SM_V')


def read(path):
    return json.loads(Path(path).read_text())


def write_atomic(path, value):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value, allow_nan=False, separators=(',', ':'))+'\n')
    tmp.replace(path)


def setup(work):
    from src.lanes.c4.eval.extractors import prepare_runtime
    from v33_model_runtime import setup_sm5
    pin = read('src/lanes/c4/eval/separator_pins.json')
    _, runtime = prepare_runtime(pin, read('src/lanes/c4/eval/separator_sources.json'))
    checkpoint, env = setup_sm5(pin['runtime_sha256'])
    import torch
    devices = [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]
    if not devices or not all('T4' in name for name in devices):
        raise RuntimeError('D3 requires Tesla T4 GPUs')
    # Store only the offline cache settings created by the original pilot.
    cache_keys = ('TORCH_HOME','HF_HUB_CACHE','HUGGINGFACE_HUB_CACHE','HF_HUB_OFFLINE',
                  'TRANSFORMERS_OFFLINE','HF_DATASETS_OFFLINE')
    write_atomic(work/'runtime.json', dict(checkpoint=str(checkpoint), runtime=runtime, devices=devices,
                                          cache={key:env[key] for key in cache_keys}))


def render_source(work, source):
    from src.lanes.c4.baselines.v33_contract import validate_fit, canonical_hash
    from v33_d3_worker import render_prepared
    spec = read(work/'spec.json')
    manifest = validate_fit(read(work/(source+'.json')))
    rows = manifest['rows']
    if not rows or any(r['source_id']!=source or not r['vocal_panel'] for r in rows):
        raise ValueError('Expected one source from the locked vocal panel')
    ctx = read(work/'runtime.json')
    env = dict(os.environ, **ctx['cache'])
    for key in ('HF_TOKEN','HUGGINGFACE_TOKEN','HUGGINGFACEHUB_API_TOKEN'):
        env.pop(key,None)
    import torch
    precision = spec['separator_precision']
    torch.backends.cuda.matmul.allow_tf32 = precision['matmul_allow_tf32']
    torch.backends.cudnn.allow_tf32 = precision['cudnn_allow_tf32']
    torch.backends.cudnn.benchmark = False
    pin = read('src/lanes/c4/eval/separator_pins.json')
    out = Path('c4-v35-d3-audio')/source
    render_prepared(dict(source_hashes=spec['source_hashes'],input_manifest_sha256=canonical_hash(manifest)),
                    manifest,rows,pin,ctx['runtime'],Path(ctx['checkpoint']),env,time.monotonic(),out)


def finished_rows(source, wanted, ref):
    folder = Path('c4-v35-d3-audio')/source
    records = []
    for row in wanted:
        key = row['pair_id']
        path = folder/key/'record.json'
        if not path.is_file():
            continue
        try:
            item = read(path)
        except json.JSONDecodeError:
            continue
        if item['pair_id']!=key or item['source_id']!=source or set(item['outputs'])!=set(ARMS):
            raise ValueError('Invalid D3 record at '+key)
        for arm,pin in item['outputs'].items():
            audio = folder/key/(arm+'.wav')
            if (pin['path']!=audio.as_posix() or not audio.is_file() or pin['frames']!=1320960 or
                    pin['subtype']!='FLOAT' or pin['sample_rate']!=44100 or pin['channels']!=2):
                raise ValueError('Incomplete D3 waveform at '+key)
        records.append(dict(source_id=source,row_id=key,outputs=item['outputs'],kernel_ref=ref))
    return records


def main(spec):
    if not (Path('/')/'kaggle'/'input').is_dir():
        raise RuntimeError('D3 inference requires private Kaggle inputs')
    from src.lanes.c4.baselines.v33_contract import canonical_hash, validate_fit
    started = time.monotonic()
    panel, manifest = spec['panel'],validate_fit(spec['input_manifest'])
    rows = manifest['rows']
    ids = [r['pair_id'] for r in rows]
    members = [(r['source_id'],r['pair_id']) for r in rows]
    if (members!=[(r['source_id'],r['row_id']) for r in panel['rows']] or
            list(dict.fromkeys(s for s,_ in members))!=panel['source_ids'] or
            len(ids)!=len(set(ids)) or len(ids)!=105 or len(panel['source_ids'])!=15 or
            set(Counter(s for s,_ in members).values())!={7} or not all(r['vocal_panel'] for r in rows) or
            panel['split']!='DEV_FIT' or panel['split_lock_sha256']!=spec['split_sha'] or
            canonical_hash(manifest)!=spec['input_sha']):
        raise ValueError('Input differs from the single fixed D3 panel')
    work = Path('c4-v35-d3-work')
    work.mkdir()
    RESULT.parent.mkdir()
    Path('c4-v35-d3-audio').mkdir()
    write_atomic(work/'spec.json', {'source_hashes':spec['source_hashes'], 'separator_precision':spec['separator_precision']})
    prior=spec.get('previous_rows',[])
    indexed={r['row_id']:r for r in prior}
    expected=dict((rid,s) for s,rid in members)
    if (len(indexed)!=len(prior) or any(expected.get(k)!=r['source_id'] or set(r['outputs'])!=set(ARMS)
                                        for k,r in indexed.items())):
        raise ValueError('Prior result does not match this panel')
    ctx={'devices':[]}
    failures=[]
    lock=threading.Lock()

    def save():
        ordered=[indexed[k] for k in ids if k in indexed]
        complete=len(ordered)==len(ids) and not failures
        wall=time.monotonic()-started
        result=dict(status='COMPLETE_C4_D3_V35' if complete else 'PARTIAL_CHECKPOINT', all_pass=complete,
                    config_sha=spec['config_sha'], kernel_ref=spec['kernel_ref'],split='DEV_FIT',
                    arms=list(ARMS),n_sources=len({r['source_id'] for r in ordered}),rows=ordered,
                    expected_pairs=len(ids),current_new_pairs=len(ordered)-len(prior),failures=failures,
                    wall_s=wall,allocated_gpus=len(ctx['devices']),gpu_h=wall*len(ctx['devices'])/3600,
                    metric_calls=0,training_steps=0)
        write_atomic(RESULT,result)

    save()
    script=str(Path(__file__).resolve())
    try:
        subprocess.run([sys.executable,script,'setup',str(work)],check=True)
        ctx=read(work/'runtime.json')
        count=min(spec['devices'],len(ctx['devices']))
        pending={}
        for source in panel['source_ids']:
            subset=[r for r in rows if r['source_id']==source and r['pair_id'] not in indexed]
            if subset:
                pending[source]=subset
                write_atomic(work/(source+'.json'),dict(manifest,rows=subset))
        schedule=list(pending.items())

        def run_slot(slot):
            for source,wanted in schedule[slot::count]:
                if time.monotonic()-started>spec['timeout_s']-spec['source_margin_s']:
                    return
                env=dict(os.environ,**ctx['cache'],CUDA_VISIBLE_DEVICES=str(slot))
                result=subprocess.run([sys.executable,script,'render',str(work),source],env=env)
                done=finished_rows(source,wanted,spec['kernel_ref'])
                with lock:
                    for item in done:
                        if item['row_id'] in indexed:
                            raise ValueError('Attempted to count a prior D3 output twice')
                        indexed[item['row_id']]=item
                    if result.returncode or len(done)!=len(wanted):
                        failures.append(dict(source_id=source,return_code=result.returncode,completed=len(done)))
                    save()
                if result.returncode or len(done)!=len(wanted):
                    return

        with ThreadPoolExecutor(max_workers=count) as pool:
            list(pool.map(run_slot,range(count)))
    except Exception as exc:
        failures.append({'stage_error':type(exc).__name__})
        print('D3 setup or render failed:',type(exc).__name__,flush=True)
        raise
    finally:
        save()


if __name__=='__main__':
    sys.path[:0]=[str(Path.cwd()/'scripts/lanes/c4'),str(Path.cwd())]
    if sys.argv[1]=='setup':
        setup(Path(sys.argv[2]))
    elif sys.argv[1]=='render':
        render_source(Path(sys.argv[2]),sys.argv[3])
    else:
        raise SystemExit('Unknown D3 worker action')
