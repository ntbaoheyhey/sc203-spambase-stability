"""C1-180 physical and CUDA allocation check before the separately timed PR5 workload."""
import json
import subprocess
import sys
import time


def observe_devices():
    driver = subprocess.check_output(['nvidia-smi','--query-gpu=name','--format=csv,noheader'],
                                     text=True,timeout=45).splitlines()
    code = ('import json,torch; print(json.dumps([torch.cuda.get_device_name(i) '
            'for i in range(torch.cuda.device_count())]))')
    visible = json.loads(subprocess.check_output([sys.executable,'-c',code],text=True,timeout=90))
    return [name.strip() for name in driver],visible


def timed_render(spec,out,render,observe=observe_devices):
    if spec['role']!='separator_selection' or out.name!='selector_pr5':
        raise ValueError('The registered timing workload is the 24-track selector')
    out.mkdir(parents=True,exist_ok=True)
    status = dict(ref=spec['ref'],version=1,role=spec['role'],image=spec['image'],
                  protocol='C4-v35-015',active_device='cuda:0',batch_rows=1,requested_rows=len(spec['items']),
                  driver_devices=[],cuda_devices=[],status='UNVERIFIED',reason='')
    start = time.perf_counter_ns()
    try:
        driver,visible=observe()
        status.update(driver_devices=driver,cuda_devices=visible)
        t4_names = {'t4','tesla t4','nvidia t4','nvidia tesla t4'}
        valid = len(driver)==len(visible)==2 and all(name.casefold() in t4_names for name in [*driver,*visible])
        status.update(status='ELIGIBLE' if valid else 'ALLOCATION_MISMATCH',
                      reason='' if valid else 'TWO_T4_REQUIRED_BEFORE_PR5')
    except (OSError,subprocess.SubprocessError,ValueError) as exc:
        status['reason']=type(exc).__name__
    elapsed = (time.perf_counter_ns()-start)/1e9
    status['allocation_check_s'] = elapsed
    status['allocation_check_gpu_hours'] = len(status['driver_devices'])*elapsed/3600 if status['driver_devices'] else None
    status['started_pr5'] = status['status']=='ELIGIBLE'
    if not status['started_pr5']:
        status['n_rendered'] = 0
    evidence=out/'hardware_check.json'
    temp=evidence.with_suffix('.tmp')
    temp.write_text(json.dumps(status,indent=2)+'\n')
    temp.replace(evidence)
    if status['started_pr5']:
        return render(spec,out)
