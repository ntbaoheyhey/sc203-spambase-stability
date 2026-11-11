"""Bind one bounded synthetic T4 profile for the unchanged matched F0 recipe."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21','scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git','show','HEAD:' + str(path)]) == path.read_bytes()
    return dict(path=str(path),sha256=sha(path))


def main():
    reenter()
    root = BASE.parent
    dest = root / 'v22/matched-device-profile-v1'
    assert not dest.exists() and not (BASE / 'f0-profile-v22').exists()
    original = read(BASE / 'train-ec-p21-v22/inputs.json')
    template_path = root / 'v22/paired-f0-preparation-v1/fgd-template.json'
    template = read(template_path)
    sigma_path = root / 'v22/f0-sigma-original40-v1/sigma.json'
    sigma = read(sigma_path)
    assert sigma['status'] == 'VERIFIED_TRAIN_LATENT_RMS'
    analysis = original['cache']['phase_r_analysis']
    audit = original['cache']['phase_r_audit']
    assert read(analysis['path'])['decision_branch'] == 'CODEC_G2_ALLOWED'
    assert read(audit['path'])['status'] == 'PASS'
    bootstrap = BASE / 'bootstrap-paired-f0-v22/collected/paired-f0-bootstrap/result.json'
    boot = read(bootstrap)
    assert boot['status'] == 'PASS_SYNTHETIC_PAIRED_F0_CONTRACTS'
    files = {
        'f0_profile_worker_v22.py': '.qa/v21/scripts/f0_profile_worker_v22.py',
        'train_ec_owner_v22.py': '.qa/v21/scripts/train_ec_owner_v22.py',
        'stage_original_metadata_v22.py': '.qa/v21/scripts/stage_original_metadata_v22.py',
        'offline_bootstrap_worker.py': '.qa/v21/scripts/offline_bootstrap_worker.py',
        'kaggle_runtime.py': 'scripts/v20/kaggle_runtime.py',
        'wheels-expected.json': str(root / 'v21/offline-wheels-v1/expected.json'),
        'sonic_panel/__init__.py': 'src/sonic_panel/__init__.py',
        template['gate_table']['path']: template['gate_table']['path'],
    }
    for module in ('fgd','dft','fgd_contracts','fgd_training','fgd_budget','paired_decoder_training'):
        name = 'sonic_panel/' + module + '.py'
        files[name] = 'src/' + name
        assert sha(files[name]) == boot['source_hashes'][name]
    assert sha(template['gate_table']['path']) == template['gate_table']['sha256']
    progress('PRE-STEP v22/bind matched synthetic T4 profile: authority=v22 V.4/F0 and section 5e; duplicate check=no prior profile submission, original paired contracts and sigma retained, zero real audio; account=lquangnhtt. One 900-second T4 session, all allocated devices charged conservatively to each arm; fresh quota/private assets required before launch. Same batch/window/loss/model as the paired template; synthetic weights never reused for scientific training.')
    dest.mkdir(parents=True,exist_ok=False)
    package = dest / 'package'
    for name,source in files.items():
        target = package / name
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target)
    subprocess.run(['python3','-m','py_compile', *[str(package / name) for name in files if name.endswith('.py')]],check=True)
    env = dict(os.environ, PYTHONPATH=str(package.resolve()))
    run = subprocess.run([str(Path('.qa/v14-device/bin/python').absolute()),'-c',
        'import f0_profile_worker_v22, train_ec_owner_v22, stage_original_metadata_v22; from sonic_panel import fgd, dft, fgd_training, paired_decoder_training'],
        cwd=package,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    (dest / 'import-check.redacted.log').write_text(run.stdout.replace(str(Path.home()),'<HOME>'))
    assert run.returncode == 0, run.stdout[-2000:]
    spec = dict(account='lquangnhtt', source_hashes={name:sha(path) for name,path in files.items()},
                offline_bootstrap=original['offline_bootstrap'], model_files=original['model_files'],
                gate_archive=original['gate_archive'],gate_members=original['gate_members'],
                gate_table=template['gate_table'],phase_r_audit=audit,phase_r_analysis=analysis,
                training=template['training'],sigma=sigma['sigma'],sigma_receipt=pin(sigma_path),
                worker_deadline_seconds=780, scientific_training=False,real_audio=False,metric_calls=0)
    entry = 'import time\nsession_started=time.monotonic()\nfrom offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nfrom f0_profile_worker_v22 import main\nmain(bundle["spec"],session_started)'
    datasets = read(BASE / 'train-ec-p21-v22/spec.json')['datasets']
    folder = pack('f0-profile-v22','lquangnhtt',files,entry,spec,gpu=True,timeout=900,datasets=datasets)
    assert len(read(folder / 'spec.json')['title']) <= 50
    record = dict(utc=utc(),status='PREPARED_SYNTHETIC_MATCHED_DEVICE_PROFILE',folder=str(folder),
                  template=pin(template_path),runtime=pin(bootstrap),sigma=pin(sigma_path),
                  model_evidence=original['model_evidence'],source_hashes=spec['source_hashes'],
                  session_timeout_seconds=900,conservative_reservation_t4_hours=2*(900+600)/3600,
                  real_audio=False,metric_calls=0,training_jobs=0,profile_jobs=0,
                  accounting='Charge actual complete profile allocation to both arm caps; synthetic checkpoints are diagnostics only',
                  next='Verify original owner-private dataset receipts and obtain fresh quota in submit_gpu; never launch real training from this receipt')
    (dest / 'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
    shutil.copyfile(__file__,dest / Path(__file__).name)
    progress('RESULT v22/matched synthetic profile prepared; isolated imports PASS, original certified numerical modules unchanged; fresh quota before the sole GPU profile. Evidence=' + str(dest / 'receipt.json'))
    checkpoint('v22 prepare bounded matched decoder device profile','Launch one verified synthetic T4 profile; continue original train caches and EC recovery, then bind matched feasible real training only after complete cache.',[dest,folder])
    print(json.dumps(dict(status=record['status'],folder=str(folder))),flush=True)


if __name__ == '__main__':
    main()
