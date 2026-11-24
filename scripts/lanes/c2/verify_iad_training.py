"""Validate small Kaggle training artifacts; never load audio or checkpoints on Mac."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
import math
from pathlib import Path


def finite(value):
    return isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value)


def verify_records(recipe,result,gpu,history,before,after,initial_step=0):
    if (not gpu.get('pass') or gpu['device_count']!=2 or not gpu['cuda_available']
            or len(gpu['devices'])!=2 or not all('T4' in name for name in gpu['devices'])):
        raise ValueError('No proof of two actual T4 devices')
    if result['status'] not in ('COMPLETE','RESUME_REQUIRED'):
        raise ValueError('Training did not return a resumable or complete result')
    step=result['step']
    if not initial_step<=step<=recipe['steps']:
        raise ValueError('Invalid checkpoint step')
    if [row['step'] for row in history]!=list(range(initial_step+1,step+1)):
        raise ValueError('Training log has missing or repeated optimizer steps')
    if result['no_x']!=recipe['no_x'] or result['latent_source']!=recipe['latent_source']:
        raise ValueError('Reported model arm differs from the planned recipe')
    if result['sources']!=recipe['require_sources'] or result['allocated_gpus']!=2:
        raise ValueError('Source membership or allocation differs from recipe')
    observed=set()
    for row in history:
        if not all(finite(row[key]) for key in ('loss','grad_norm','seconds')):
            raise ValueError('Nonfinite training result')
        if len(row['samples'])!=recipe['accumulation']:
            raise ValueError('Microbatch accumulation differs from recipe')
        observed.update(sample['source_id'] for sample in row['samples'])
    if len(observed)>recipe['require_sources']:
        raise ValueError('Training log includes undeclared sources')
    if result['fixed_probe_before']!=before or before['n_sources']!=recipe['probe_sources']:
        raise ValueError('Fixed TRAIN probe baseline changed')
    coord=lambda row:{key:row[key] for key in ('source_id','variant_id','start_sample','frames','chunk_index') if key in row}
    probe_coords=[coord(row) for row in before['rows']]
    if (len(probe_coords)!=recipe['probe_sources']
            or len({row['source_id'] for row in probe_coords})!=recipe['probe_sources']):
        raise ValueError('Fixed probe must contain one window per declared source')
    probes=[before]
    complete=result['status']=='COMPLETE'
    if complete:
        if step!=recipe['steps'] or after is None or result['fixed_probe_after']!=after:
            raise ValueError('Complete training lacks the declared final step/probe')
        if [coord(row) for row in after['rows']]!=probe_coords or after['n_sources']!=before['n_sources']:
            raise ValueError('Post-training probe uses different native windows')
        probes.append(after)
        if result['fixed_probe_loss_decreased']!=(after['mean_loss']<before['mean_loss']):
            raise ValueError('Fixed probe decrease flag disagrees with recorded losses')
    elif after is not None or result['fixed_probe_after'] is not None:
        raise ValueError('Incomplete session cannot claim a final fixed probe')
    for probe in probes:
        if not finite(probe['mean_loss']) or any(not all(finite(row[key]) for key in
                ('loss','wave_l1','mrstft')) for row in probe['rows']):
            raise ValueError('Nonfinite fixed TRAIN probe')
    checkpoint=result['checkpoint_sha256']
    if len(checkpoint)!=64 or set(checkpoint)-set('0123456789abcdef'):
        raise ValueError('Checkpoint needs a valid recorded SHA256')
    smoke=complete and recipe['steps']==200 and recipe['require_sources']==8 and len(observed)==8
    return dict(complete=complete,step=step,observed_sources=len(observed),
        fixed_probe_loss_decreased=result['fixed_probe_loss_decreased'],
        train_200_step_smoke_complete=bool(smoke and result['fixed_probe_loss_decreased']),
        checkpoint_sha256=checkpoint,finite_training_and_probes=True,
        fixed_probe_before=before['mean_loss'],fixed_probe_after=after['mean_loss'] if after else None,
        scope='Fixed TRAIN windows; no DEV_FIT or held-out quality claim')


def verify(folder):
    folder=Path(folder);job=json.loads((folder/'manifest.json').read_text())
    if job['status']!='COMPLETE':
        raise ValueError('Only a terminal mountable notebook can provide a training checkpoint')
    root=Path(__file__).resolve().parents[3]
    for entry in job['outputs']:
        path=root/entry['path']
        if hashlib.sha256(path.read_bytes()).hexdigest()!=entry['sha256']:
            raise ValueError('Collected training artifact hash changed')
    output=folder/'collected/iad-train'
    read=lambda name:json.loads((output/name).read_text())
    result=read('result.json');before=read('probe_before.json')
    after=read('probe_after.json') if (output/'probe_after.json').exists() else None
    history=[json.loads(line) for line in (output/'train.jsonl').read_text().splitlines() if line]
    release=json.loads((root/job['c3_data']['result_path']).read_text())
    allowed={str(row['source_id']) for row in release.get('rows',release.get('items',[]))}
    if any(str(sample['source_id']) not in allowed for row in history for sample in row['samples']):
        raise ValueError('Training coordinates are outside the pinned source membership')
    if any(str(row['source_id']) not in allowed for row in before['rows']):
        raise ValueError('Fixed probe is outside the pinned training membership')
    recipe=read('recipe.json')
    for key,value in job['recipe'].items():
        if key not in ('resume','resume_sha256','session_seconds') and recipe[key]!=value:
            raise ValueError('Runtime recipe differs from submitted field: '+key)
    checked=verify_records(job['recipe'],result,read('gpu_preflight.json'),history,before,after,
                           initial_step=(job.get('resume_from') or {}).get('step',0))
    return dict(status='VERIFIED_IAD_TRAINING_METADATA',utc=datetime.now(timezone.utc).isoformat(),
        kernel_ref=job['kernel_ref'],version=job['version'],code_commit=job['code_commit'],
        result_sha256=hashlib.sha256((output/'result.json').read_bytes()).hexdigest(),
        checkpoint_bytes_remain_on_kaggle=True,checkpoint_tensor_readback='Pending remote resume/render',**checked)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('folder');parser.add_argument('--output')
    args=parser.parse_args();result=verify(args.folder)
    if args.output:
        path=Path(args.output).resolve();root=Path(__file__).resolve().parents[3]/'outputs/lanes/c2'
        assert path.is_relative_to(root)
        path.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
