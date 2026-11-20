"""Checkpoint completed, source-disjoint render groups within a Kaggle session."""
from argparse import Namespace
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def render_on_device(args, working, index):
    # Each process sees one GPU as cuda:0. It executes the original renderer.
    env = os.environ.copy()
    visible = env.get('CUDA_VISIBLE_DEVICES')
    devices = visible.split(',') if visible else ['0','1']
    env['CUDA_VISIBLE_DEVICES'] = devices[index].strip()
    env['PYTHONPATH'] = os.pathsep.join(filter(None,[str(working/'iad-code'),env.get('PYTHONPATH')]))
    program = ('import sys,json; from argparse import Namespace; from iad.render import render; '
               'render(Namespace(**json.load(sys.stdin)))')
    subprocess.run([sys.executable,'-c',program],input=json.dumps(args),text=True,check=True,env=env,cwd=working)


def render_group(spec, base_args, working, render, part, device):
    dest = working/part['name']
    args = dict(base_args, row_start=part['row_start'], row_count=len(part['row_ids']), output=str(dest))
    if part.get('latent'):
        release = part['latent']
        latent = find_input('c3-v33-latents/result.json',release['result_sha256'])
        args.update(latent_manifest=str(latent),latent_data_root=str(latent.parent),
                    latent_manifest_sha256=release['result_sha256'],latent_kernel_ref=release['kernel_ref'])
    if device is None:
        manifest = render(Namespace(**args))
    else:
        render_on_device(args, working, device)
        manifest = json.loads((dest/'manifest.json').read_text())
    request = json.loads((dest/'scoring_request.json').read_text())
    sources = {str(item['source_id']) for item in request['items']}
    ids = [item['row_id'] for item in request['items']]
    expected = {(key,arm) for key in ids for arm in request['candidate_arms']}
    actual = {(row['row_id'],row['arm']) for row in manifest['rows']}
    if (ids != part['row_ids'] or actual != expected or len(actual) != len(manifest['rows'])
            or manifest['checkpoint_sha256'] != spec['training']['checkpoint_sha256']
            or manifest['checkpoint_step'] != spec['training']['steps'] or len(sources) != part['n_sources']):
        raise ValueError('Incomplete cohort, strength sweep or wrong checkpoint in '+part['name'])
    return dict(name=part['name'],sources=sorted(sources),n_pairs=len(ids),n_outputs=len(actual),
                scoring_request=part['name']+'/scoring_request.json')


def render_segments(spec, args, working, render, started):
    finished = []
    durations = []
    slots = spec.get('render_devices',1)
    if slots not in (1,2):
        raise ValueError('Expected one or two GPU workers')
    parts = spec['segments']
    target = working/'iad-render-runtime/progress.json'

    def record(part):
        finished.append(part)
        snapshot = dict(status='PARTIAL_RENDER',segments=finished,kernel_ref=spec['kernel_ref'],
                        checkpoint_sha256=spec['training']['checkpoint_sha256'],x_source=args.get('x_source','x'))
        temp = target.with_suffix('.tmp')
        temp.write_text(json.dumps(snapshot,indent=2)+'\n')
        temp.replace(target)
        print(json.dumps(dict(completed=part['name'],pairs=part['n_pairs'],waveforms=part['n_outputs'])),flush=True)

    for offset in range(0,len(parts),slots):
        if durations and time.monotonic()-started+max(durations)*1.25+180 >= spec['timeout_s']:
            break
        before=time.monotonic()
        batch=parts[offset:offset+slots]
        if slots == 1:
            record(render_group(spec,args,working,render,batch[0],None))
        else:
            # A sibling that finishes remains usable if the other subprocess fails.
            failure=None
            with ThreadPoolExecutor(max_workers=slots) as pool:
                futures=[pool.submit(render_group,spec,args,working,render,part,i) for i,part in enumerate(batch)]
                for future in as_completed(futures):
                    try:
                        record(future.result())
                    except Exception as error:
                        failure=error
            if failure is not None:
                raise failure
        durations.append(time.monotonic()-before)
    return dict(status='COMPLETE_IAD_RENDER' if len(finished)==len(parts) else 'PARTIAL_RENDER',
                segments=finished,n_sources=len({s for p in finished for s in p['sources']}),
                n_pairs=sum(p['n_pairs'] for p in finished),n_rows=sum(p['n_outputs'] for p in finished),
                checkpoint_sha256=spec['training']['checkpoint_sha256'],wall_s=time.monotonic()-started,
                code_commit=spec['code_commit'],render_devices=slots,quality_metrics_computed=0)
