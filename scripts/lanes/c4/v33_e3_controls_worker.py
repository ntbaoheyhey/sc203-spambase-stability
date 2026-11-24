"""Exercise paired E3 transport, prior admissions, and exact no-X restore on CPU."""
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import time


def main(spec):
    assert (Path('/')/'kaggle/working').is_dir()
    started=time.monotonic()
    for name,expected in spec['source_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==expected
    out=Path('c4-v33-e3-controls');out.mkdir(exist_ok=False)
    suites=[]
    for name in ['test_v33_training.py','test_v33_render.py','test_v33_resume.py','test_v33_e3.py']:
        with (out/(name+'.log')).open('w') as stream:
            check=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests/lanes/c4',
                                  '-p',name,'-v'],stdout=stream,stderr=subprocess.STDOUT)
        suites.append(dict(suite=name,passed=check.returncode==0))
    result=dict(status='COMPLETE_C4_E3_CONTROLS',all_pass=False,suites=suites,
        source_hashes=spec['source_hashes'],gpu_h=0,real_audio_reads=0,metric_calls=0,
        metadata_controls=30,scope='Remote CPU transport/admission and synthetic no-X continuation only')
    if all(row['passed'] for row in suites):
        from src.lanes.c4.baselines.v33_e3_delivery import validate_e3_delivery
        from scripts.lanes.c4.v33_dft0_e3_worker import stage_sources,sha
        d=validate_e3_delivery(json.loads(Path(spec['delivery_path']).read_text()))
        ns={'__name__':'pinned_c2_e3_runtime_control'}
        exec(compile(d['intake']['transport_sources']['scripts/lanes/c2/k0_wheel_runtime.py'],
                     'pinned_c2_e3_runtime_control.py','exec'),ns)
        result['runtime']=ns['k0_wheel_runtime'](d['dft0_spec'])
        code=out/'iad-code';stage_sources(d['dft0_spec'],d['intake']['c2_files'],code)
        import torch
        from test_iad import tiny,inputs,one_step
        from iad.checkpoint import save_checkpoint,load_checkpoint
        torch.set_num_threads(2)
        model=tiny(no_x=True);z,x=inputs()
        optimizer=torch.optim.AdamW(model.trainable_parameters(),lr=0.01)
        scaler=torch.amp.GradScaler('cuda',enabled=False)
        for _ in range(3):one_step(model,optimizer,z,x)
        recipe=dict(scope='synthetic_native_code_no_x_resume_only',no_x=True,seed=41)
        progress=dict(probes=[dict(source_id='synthetic')],initial_probe=dict(mean_loss=1.0))
        with tempfile.TemporaryDirectory() as directory:
            checkpoint=Path(directory)/'resume.pt'
            save_checkpoint(checkpoint,model,optimizer,scaler,recipe=recipe,step=3,elapsed_seconds=1,progress=progress)
            expected_loss=one_step(model,optimizer,z,x);expected_state=model.learned_state()
            expected_torch=torch.rand(3);expected_python=random.random()
            other=tiny(no_x=True);other_opt=torch.optim.AdamW(other.trainable_parameters(),lr=0.01)
            other_scaler=torch.amp.GradScaler('cuda',enabled=False);restored={}
            step,elapsed=load_checkpoint(checkpoint,other,other_opt,other_scaler,recipe=recipe,
                expected_sha256=sha(checkpoint),progress=restored)
            actual_loss=one_step(other,other_opt,z,x)
            assert expected_loss==actual_loss
            assert all(torch.equal(v,other.learned_state()[k]) for k,v in expected_state.items())
            assert torch.equal(expected_torch,torch.rand(3)) and expected_python==random.random()
            assert step==3 and elapsed==1 and restored==progress
        result.update(all_pass=True,no_x_next_step_exact=True,optimizer_restored=True,
            cpu_rng_restored=True,python_rng_restored=True,fixed_probe_progress_restored=True,
            cuda_rng_scope='Not exercised on CPU; original C2 loader checks topology')
    result['wall_s']=time.monotonic()-started
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    assert result['all_pass'],'Preserve failed E3 controls'
