"""Prepare FP32 Cv and stems for the locked synthetic validation, Kaggle only."""
from pathlib import Path
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time


def main(spec):
    assert Path('/kaggle/input').exists()
    from k0_regeneration_worker import sha
    started = time.perf_counter()
    roots = [p.parent for p in Path('/kaggle/input').rglob('k0-stage/result.json') if sha(p) == spec['runtime_sha256']]
    assert len(roots) == 1
    runtime = roots[0]
    pins = json.loads((runtime/'result.json').read_text())['assets']
    for pin in pins:
        assert sha(runtime/pin['path']) == pin['sha256']
    for pin in spec['wheels']['files']:
        assert sha(runtime/'wheels'/pin['filename']) == pin['sha256']
    os.environ['PIP_NO_INDEX'] = '1'; os.environ['PIP_FIND_LINKS'] = str(runtime/'wheels')
    from kaggle_runtime import configure
    configure()
    # configure() may execv this script; create outputs only after that boundary.
    out = Path('t5-assets'); out.mkdir()
    archives=[p for p in Path('/kaggle/input').rglob('analysis-wheels.bin') if sha(p)==spec['analysis_wheels']['archive_sha256']]
    assert len(archives)==1 and archives[0].stat().st_size==spec['analysis_wheels']['archive_bytes']
    analysis_wheels=out/'wheels';analysis_wheels.mkdir()
    with tarfile.open(archives[0]) as tar:
        for member in tar.getmembers():
            assert member.isfile() and Path(member.name).name==member.name
        tar.extractall(analysis_wheels,filter='data')
    wheel_paths=[]
    for pin in spec['analysis_wheels']['files']:
        path=analysis_wheels/pin['filename']
        assert path.stat().st_size==pin['bytes'] and sha(path)==pin['sha256']
        wheel_paths.append(str(path))
    subprocess.run([sys.executable,'-m','pip','install','-q','--no-index','--no-deps',*wheel_paths],check=True)
    import numpy as np
    import soundfile as sf
    import torch
    from diffusers import AutoencoderOobleck
    from core import fit_length, Config
    from runlog import append_run
    from stems import StemCache
    clean_roots = [p.parent for p in Path('/kaggle/input').rglob('train-stage/result.json') if sha(p) == spec['clean_stage_sha256']]
    label_roots = [p.parent for p in Path('/kaggle/input').rglob('v25-vocals/vocal_labels.csv') if sha(p) == spec['labels_sha256']]
    assert len(clean_roots) == len(label_roots) == 1
    torch.set_num_threads(2)
    torch.backends.cuda.matmul.allow_tf32 = True; torch.backends.cudnn.allow_tf32 = True
    vae = AutoencoderOobleck.from_pretrained(str(runtime/'runtime/vae/vae'),local_files_only=True).to('cuda:0').eval().requires_grad_(False)
    os.environ['TORCH_HOME'] = '/kaggle/working/demucs-cache'
    checkpoint_dir=Path(os.environ['TORCH_HOME'])/'hub/checkpoints';checkpoint_dir.mkdir(parents=True)
    for pin in spec['demucs_checkpoints']:
        candidates=[p for p in Path('/kaggle/input').rglob(pin['file']) if sha(p)==pin['sha256']]
        assert candidates, 'Pinned HTDemucs checkpoint missing from the owner-local input'
        shutil.copyfile(candidates[0],checkpoint_dir/pin['file'])
    separator = StemCache(out/'stems',device='cuda:1')
    rows = []
    for item in spec['items']:
        begin = time.perf_counter()
        c = clean_roots[0]/item['C_file']; assert sha(c) == item['C_sha256']
        cs = label_roots[0]/item['stems_file']; assert sha(cs) == item['stems_sha256']
        wave,sr = sf.read(c,dtype='float32',always_2d=True)
        assert sr == 44100 and wave.shape == (1323000,2)
        torch.manual_seed(0);torch.cuda.manual_seed_all(0)
        with torch.inference_mode():
            z = vae.encode(torch.from_numpy(wave.T.copy())[None].cuda()).latent_dist.mode()
            decoded = vae.decode(z).sample.float().cpu().clamp(-1,1)
        assert decoded.shape[-1] == 1320960
        folder = out/'audio'/item['source_id']; folder.mkdir(parents=True)
        shutil.copyfile(c,folder/'C.wav'); shutil.copyfile(cs,folder/'C-stems.npz')
        sf.write(folder/'Cv.wav',fit_length(decoded,1323000)[0].T.numpy(),sr,subtype='FLOAT')
        cv_stems = separator.separate(folder/'Cv.wav')
        row = dict(source_id=item['source_id'],valid_frames=1320960,split='train',vocal_class=spec.get('vocal_class','vocal'),
            C_file=str((folder/'C.wav').relative_to(out)),C_sha256=sha(folder/'C.wav'),
            Cv_file=str((folder/'Cv.wav').relative_to(out)),Cv_sha256=sha(folder/'Cv.wav'),
            C_stems_file=str((folder/'C-stems.npz').relative_to(out)),C_stems_sha256=sha(folder/'C-stems.npz'),
            Cv_stems_file=str(Path(cv_stems['stems_file']).relative_to(out)),Cv_stems_sha256=cv_stems['stems_sha256'])
        elapsed = time.perf_counter()-begin
        append_run(out/'RUN_REGISTRY.csv',spec,Config.preset('EXACT'),dict(id=item['source_id'],source_id=item['source_id'],official_split='train'),elapsed,
            dict(operation='vae_only_and_htdemucs',valid_frames=1320960,vae_mode='mode',vae_precision='FP32',checkpoints=separator.checkpoints))
        rows.append(row)
        with (out/'per_source.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
        print('T5_ASSET',item['source_id'],len(rows),flush=True)
    wall = time.perf_counter()-started
    result = dict(status='COMPLETE_T5_C_CV_STEMS',n_sources=len(rows),rows=rows,wall_s=wall,gpu_h=2*wall/3600,
        cohort_sha256=spec['cohort_sha256'],valid_frames=1320960,checkpoints=separator.checkpoints,
        registry_sha256=sha(out/'RUN_REGISTRY.csv'),training_steps=0)
    (out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
