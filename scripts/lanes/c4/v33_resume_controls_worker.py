"""Check resume metadata and exact no-X optimizer/RNG restoration on Kaggle CPU."""
import importlib.util
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import time

from v33_dft0_full_worker import sha


def main(spec):
    assert (Path('/')/'kaggle/working').is_dir()
    started = time.perf_counter()
    for name, expected in spec['source_hashes'].items():
        assert sha(name) == expected
    out = Path('c4-v33-resume-controls'); out.mkdir(exist_ok=False)
    with (out/'tests.log').open('w') as stream:
        checked = subprocess.run([sys.executable,'-m','unittest','discover','-s','tests/lanes/c4',
                                  '-p','test_v33_resume.py','-v'], stdout=stream, stderr=subprocess.STDOUT)
    assert checked.returncode == 0, 'Preserve failed metadata controls'
    delivery = json.loads(Path(spec['delivery_path']).read_text())
    from src.lanes.c4.baselines.v33_dft0_delivery import validate_delivery
    validate_delivery(delivery)
    namespace = {'__name__':'c4_pinned_c2_controls','__file__':'c4_pinned_c2_controls.py'}
    exec(compile(delivery['c2_worker_source'], namespace['__file__'], 'exec'), namespace)
    runtime = namespace['offline_runtime'](delivery['c2_spec'])
    code = out/'iad-code'; code.mkdir()
    for name, body in delivery['c2_files'].items():
        target = code/name; target.parent.mkdir(parents=True, exist_ok=True); target.write_text(body)
    sys.path.insert(0,str(code.resolve()))
    module_spec = importlib.util.spec_from_file_location('pinned_c2_tests',code/'test_iad.py')
    tests = importlib.util.module_from_spec(module_spec); module_spec.loader.exec_module(tests)
    import torch
    from iad.checkpoint import save_checkpoint, load_checkpoint
    torch.set_num_threads(2)
    model = tests.tiny(no_x=True); z, x = tests.inputs()
    optimizer = torch.optim.AdamW(model.trainable_parameters(),lr=0.01)
    scaler = torch.amp.GradScaler('cuda',enabled=False)
    for _ in range(3): tests.one_step(model,optimizer,z,x)
    recipe = dict(scope='synthetic_no_x_resume_only', no_x=True, seed=41)
    progress = dict(probes=[dict(source_id='synthetic')], initial_probe=dict(mean_loss=1.0))
    with tempfile.TemporaryDirectory() as directory:
        checkpoint = Path(directory)/'resume.pt'
        save_checkpoint(checkpoint,model,optimizer,scaler,recipe=recipe,step=3,elapsed_seconds=1,progress=progress)
        expected_loss = tests.one_step(model,optimizer,z,x)
        expected_state = model.learned_state(); expected_torch = torch.rand(3); expected_python = random.random()
        other = tests.tiny(no_x=True); other_opt = torch.optim.AdamW(other.trainable_parameters(),lr=0.01)
        other_scaler = torch.amp.GradScaler('cuda',enabled=False); restored = {}
        step, elapsed = load_checkpoint(checkpoint,other,other_opt,other_scaler,recipe=recipe,
                                       expected_sha256=sha(checkpoint),progress=restored)
        actual_loss = tests.one_step(other,other_opt,z,x)
        exact = expected_loss == actual_loss and all(torch.equal(value,other.learned_state()[key])
                                                     for key,value in expected_state.items())
        assert exact and torch.equal(expected_torch,torch.rand(3)) and expected_python == random.random()
        assert step == 3 and elapsed == 1 and restored == progress
    result = dict(status='COMPLETE_C4_V33_RESUME_CONTROLS',all_pass=True,
        source_hashes=spec['source_hashes'],metadata_controls=5,no_x_next_step_exact=True,
        optimizer_restored=True,cpu_rng_restored=True,python_rng_restored=True,
        fixed_probe_progress_restored=True,cuda_rng_scope='Not exercised by CPU control; original C2 loader checks topology',
        runtime=runtime,wall_s=time.perf_counter()-started,gpu_h=0,real_audio_reads=0,metric_calls=0,
        scope='Synthetic no-X resume and metadata only; not full model training or quality')
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
