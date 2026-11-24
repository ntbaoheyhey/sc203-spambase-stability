"""Verify the full E2 metadata and remote checkpoint presence without downloading it."""
from datetime import datetime,timezone
import hashlib
import json
import math
from pathlib import Path
import subprocess

from verify_job import verify
from kaggle_access import authenticate,output_pages
from intake_v33_dft0_renderer import remote_small


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    folder=Path('outputs/lanes/c4/jobs/c4-v33-dft0-e2a-full-r1')
    proof=verify(folder);manifest=json.loads((folder/'manifest.json').read_text())
    root=folder/'collected/c4-v33-dft0-e2a-full'
    result=json.loads((root/'result.json').read_text());child=result['train_result']
    api=authenticate(manifest['account'])
    assert remote_small(api,manifest['kernel_ref'],manifest['result_path'],proof['result_sha256'])==(root/'result.json').read_bytes()
    delivery=json.loads(Path('outputs/lanes/c4/inputs/v33/dft0_full_e2_delivery.json').read_text())
    assert result['training_contract']==manifest['training_contract']==delivery['training_contract']
    assert result['training_complete'] and child['status']=='COMPLETE' and result['resume_plan'] is None
    assert child['step']==400 and child['sources']==64 and child['no_x'] is True
    assert child['latent_source']=='oracle' and child['scientific_quality_evaluated'] is False
    assert child==json.loads((root/'c2-worker-result.json').read_text())
    assert result['metric_calls']==0 and result['quality_scores_read'] is False
    accelerator=json.loads((root/'accelerator.json').read_text())
    assert result['accelerator']==accelerator and accelerator['cuda_available']
    assert accelerator['visible_gpu_count']==child['allocated_gpus']==2
    assert accelerator['gpu_names']==['Tesla T4','Tesla T4'] and not accelerator['device_errors']
    recipe=json.loads((root/'recipe.json').read_text())
    for key,value in delivery['dft0_spec']['recipe'].items():
        if key not in {'resume','resume_sha256','session_seconds'}:assert recipe[key]==value,key
    assert recipe['code_commit']=='c2e18eb14ba516ceff9942aa42082f7cf0e971a7'
    assert recipe['manifest_sha256']==delivery['training_contract']['manifest_sha256']
    assert recipe['split_lock_sha256']==delivery['training_contract']['split_lock_sha256']
    assert recipe['precision']=='fp32' and recipe['tf32_matmul'] and recipe['tf32_cudnn']
    assert recipe['architecture']==child['architecture']
    assert child['architecture']['trainable_parameters']==78122626
    assert child['architecture']['encoder_frozen'] and not child['architecture']['decoder_frozen']
    rows=[json.loads(line) for line in (root/'train.jsonl').read_text().splitlines()]
    assert len(rows)==400 and [r['step'] for r in rows]==list(range(1,401))
    assert all(math.isfinite(r[k]) for r in rows for k in ['loss','grad_norm'])
    binding=delivery['stage_binding'];ids=set(binding['source_ids'])
    assert all(len(r['samples'])==4 and all(s['source_id'] in ids and s['frames']==96
               and s['start_sample']>=0 for s in r['samples']) for r in rows)
    pool=json.loads((root/'pool-verify.json').read_text())
    assert pool['all_pass'] and pool['binding']==binding and pool['n_sources']==64
    assert pool['verified_audio_files']==len(pool['rows'])==128
    assert set(r['source_id'] for r in pool['rows'])==ids
    assert all(r['frames']==1323000 and r['sample_rate']==44100 and r['channels']==2
               and r['subtype']=='PCM_16' for r in pool['rows'])
    before=json.loads((root/'probe_before.json').read_text());after=json.loads((root/'probe_after.json').read_text())
    assert before==child['fixed_probe_before'] and after==child['fixed_probe_after']
    assert before['n_sources']==after['n_sources']==8
    assert [{k:r[k] for k in ['source_id','variant_id','start_sample','frames']} for r in before['rows']]==[
        {k:r[k] for k in ['source_id','variant_id','start_sample','frames']} for r in after['rows']]
    checkpoint='c4-v33-dft0-e2a-full/latest.pt'
    found=[entry.file_name for page in output_pages(api,manifest['kernel_ref']) for entry in page.files if entry.file_name==checkpoint]
    assert found==[checkpoint]
    assert manifest['training_reservation']['gpu_hours']==result['charged_reserved_gpu_hours']==2
    record=dict(utc=datetime.now(timezone.utc).isoformat(),status='VERIFIED_DFT0_FULL_E2',
        kernel_ref=manifest['kernel_ref'],version=manifest['version'],submission_commit=manifest['submission_commit'],
        result_sha256=proof['result_sha256'],checkpoint_sha256=child['checkpoint_sha256'],
        checkpoint_downloaded=False,checkpoint_present_remote=True,
        checkpoint_content_hash_scope='Immutable Kaggle wrapper hashes actual checkpoint; receipt independently read back',
        actual_gpus=accelerator['gpu_names'],steps=400,sources=64,verified_train_audio_files=128,
        trainable_parameters=child['architecture']['trainable_parameters'],all_loss_gradient_finite=True,
        elapsed_training_seconds=child['elapsed_training_seconds'],worker_seconds=result['wall_s'],
        max_cuda_memory_bytes=child['max_cuda_memory_bytes'],
        fixed_train_probe_before=before['mean_loss'],fixed_train_probe_after=after['mean_loss'],
        probe_scope=before['scope'],fixed_probe_coordinates_unchanged=True,
        reserved_gpu_hours=2,e2a_total_reserved_gpu_hours=6,quality_scores_read=False,
        fresh_original_decoder=True,local_scientific_execution=False)
    target=Path('outputs/lanes/c4/provenance/dft0_full_e2_verified_v33.json')
    target.write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record))


if __name__=='__main__':
    main()
