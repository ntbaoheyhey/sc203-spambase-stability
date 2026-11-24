"""Recompute allocated GPU-hours and wall time per input second at batch level."""
import csv
import json
import math
from collections import Counter, defaultdict


def main(spec,out):
    attempts, totals, last_steps = [], {}, {}
    training = defaultdict(list)
    for job in spec['jobs']:
        variant = job['variant']
        seconds,devices = job['wall_s'],job['allocated_gpus']
        if not math.isfinite(seconds) or seconds<0 or devices not in (0,2):
            raise ValueError('Invalid measured wall time or T4 allocation')
        hours = seconds*devices/3600
        row = {k:job.get(k) for k in ('variant','phase','ref','source_commit','result_path','device_log_sha256',
                                      'status','n_sources','wall_s','allocated_gpus','reported_gpu_hours')}
        row.update(gpu_hours=hours,k4_status='MATCH' if abs(hours-job['reported_gpu_hours'])<=0.500001e-6 else 'REVIEW')
        if job['phase']=='TRAIN':
            parents=job['resume_refs']
            start=last_steps[parents[0]] if parents else 0
            end=job['step_end']
            if len(parents)>1 or end<start or (devices==0 and end!=start):
                raise ValueError('Inconsistent training continuation')
            row.update(step_start=start,step_end=end,new_steps=end-start)
            last_steps[job['ref']]=end
            training[variant].append(row)
        else:
            clips,arms = job['clips'],job['arms']
            ids = {key for key,_,_,_,_ in clips}
            sources = {source for _,source,_,_,_ in clips}
            if len(clips)!=len(ids) or (len(ids),len(sources))!=(job['n_pairs'],job['n_sources']):
                raise ValueError('Render membership differs from its worker result')
            counts=Counter(arm for _,_,_,_,outputs in clips for arm in outputs)
            if any(set(outputs)!=set(arms) or end-start!=30 for _,_,start,end,outputs in clips):
                raise ValueError('Incomplete render grid or wrong input duration')
            if sum(counts.values())!=job['n_outputs']:
                raise ValueError('Waveform count differs from completed worker outputs')
            input_seconds=sum(end-start for _,_,start,end,_ in clips)
            row.update(n_pairs=len(ids),waveforms=job['n_outputs'],input_seconds=input_seconds,
                       wall_s_per_input_s=seconds/input_seconds)
            runs=training[variant]
            if variant in totals or sum(r['new_steps'] for r in runs)!=(0 if variant=='D3' else 2000):
                raise ValueError('Incomplete training history or repeated render')
            totals[variant]=dict(variant=variant,train_steps=sum(r['new_steps'] for r in runs),
                train_gpu_hours=math.fsum(r['gpu_hours'] for r in runs),
                allocation_failures=sum(r['status']=='ERROR_GPU_ALLOCATION' for r in runs),
                render_ref=job['ref'],render_wall_s=seconds,render_allocated_gpus=devices,render_gpu_hours=hours,
                n_sources=len(sources),n_pairs=len(ids),input_seconds=input_seconds,waveforms=job['n_outputs'],
                waveforms_by_arm=json.dumps(counts,sort_keys=True),wall_s_per_input_s=seconds/input_seconds,
                k4_status='MATCH' if all(r['k4_status']=='MATCH' for r in [*runs,row]) else 'REVIEW')
        attempts.append(row)
    if set(totals)!={'prompt-vocal','no-prompt','no-vocal','D3'} or len({r['ref'] for r in attempts})!=len(attempts):
        raise ValueError('Missing configuration or repeated Kaggle ref')
    out.mkdir(exist_ok=True)
    for name,rows in [('cost_attempts.csv',attempts),('cost_t4.csv',list(totals.values()))]:
        with (out/name).open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
            writer.writeheader()
            writer.writerows(rows)
