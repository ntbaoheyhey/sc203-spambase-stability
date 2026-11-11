"""Bind the prepared CPU audit to all completed original audio/EC owners."""
import copy
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21','scripts/v20']
from phase_r_step import reenter, progress, checkpoint, read, sha, utc
from pack_job import BASE, pack


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git','show','HEAD:'+str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path),sha256=sha(path))


def collection(folder):
    record = pin(folder/'metadata-collection.json')
    value = read(record['path'])
    assert value['status'] == 'COMPLETE'
    assert all(sha(row['path']) == row['sha256'] for row in value['files'])
    return record


def main():
    reenter()
    root = BASE.parent
    dest = root/'v22/full-cache-launch-binding-v1'
    assert not dest.exists() and not (BASE/'full-train-cache-v22').exists()
    prep_path = pin(root/'v22/full-train-cache-execution-preparation-v1/receipt.json')
    prep = read(prep_path['path'])
    assert prep['status'] == 'PREPARED_COMPLETE_TRAIN_CACHE_CPU_EXECUTOR' and prep['tests'] == 39
    access_pin = pin(root/'v22/full-cache-access-v1/access-plan.json')
    access = read(access_pin['path'])
    assert access['sources'] == 570 and len(access['partitions']) == 21
    successful = BASE/'f0-cache-io-r1-v22'
    io = read(pin(successful/'collected/f0-cache-io/result.json')['path'])
    template = read(pin(successful/'inputs.json')['path'])
    assert io['status'] == 'PASS_ORIGINAL_TRAIN_CACHE_CPU_IO_PROFILE'
    package = root/'v22/full-train-cache-execution-preparation-v1/package'
    files = {name:str(package/name) for name in prep['source_hashes']}
    assert all(sha(path) == prep['source_hashes'][name] for name,path in files.items())
    parts, evidence, seen_sources, seen_samples = [], [], set(), set()
    for owner in access['partitions']:
        folder = Path(owner['ec_folder'])
        inputs = read(pin(folder/'inputs.json')['path'])
        spec = read(pin(folder/'spec.json')['path'])
        assert spec['ref'] == owner['ec_ref']
        ec_identity = pin(folder/'submission.json')
        assert read(ec_identity['path'])['ref'].removeprefix('/code/') == owner['ec_ref']
        ec_collection = collection(folder)
        result_pin = pin(folder/'collected/train-ec-owner/result.json')
        result = read(result_pin['path'])
        assert result['status'] == 'COMPLETE_FROZEN_TRAIN_EC_PARTITION'
        assert result['partition'] == owner['index']
        ec_path = folder/'collected'/result['result']['path']
        ec_pin = pin(ec_path)
        assert ec_pin['sha256'] == result['result']['sha256']
        ec = read(ec_path)
        assert ec['status'] == 'VERIFIED_TRAIN_PARTITION_AUDIO_AND_EC'
        cache = copy.deepcopy(inputs['cache'])
        audio_path = Path(cache['audio_result']['path'])
        audio_folder = next(p for p in audio_path.parents if p.parent == BASE)
        audio_collection = collection(audio_folder)
        audio_identity = pin(audio_folder/'submission.json')
        assert read(audio_identity['path'])['ref'].removeprefix('/code/') == owner['audio_ref']
        audio_pin = pin(audio_path)
        assert audio_pin == cache['audio_result'] and ec['audio_result']['sha256'] == audio_pin['sha256']
        assert inputs['model_files'] == template['model_files']
        for key in ('phase_r_analysis','phase_r_audit','manifest','expected_lfs'):
            assert cache[key] == template['cache'][key]
        sources = set(cache['source_ids'])
        assert sources == set(owner['source_ids']) and not seen_sources.intersection(sources)
        samples = {row['id'] for row in ec['rows']}
        assert len(samples) == 7*len(sources) == len(ec['rows']) and not seen_samples.intersection(samples)
        seen_sources.update(sources)
        seen_samples.update(samples)
        parts.append(dict(index=owner['index'],io_spec=dict(cache=cache,ec_result=ec_pin,
            model_files=inputs['model_files'],owner_refs=dict(audio=owner['audio_ref'],ec=owner['ec_ref']))))
        for item in (audio_pin,ec_pin):
            files[item['path']] = item['path']
        evidence.append(dict(index=owner['index'],audio_collection=audio_collection,ec_collection=ec_collection,
            audio_submission=audio_identity,ec_submission=ec_identity,result=result_pin,sources=len(sources),samples=len(samples)))
    assert len(seen_sources) == 570 and len(seen_samples) == 3990
    layout_pin = pin(root/'v21/fgd-train-cache-layout-v1/plan.json')
    files[layout_pin['path']] = layout_pin['path']
    full_cache = {key:template['cache'][key] for key in ('phase_r_audit','phase_r_analysis','manifest','expected_lfs')}
    full_cache.update(layout=layout_pin,model_files=template['model_files'],partitions=parts)
    bound = math.ceil((2*io['partition_verification_seconds']*570/io['sources']+900+2*sum(r['seconds'] for r in io['timings']))/60)*60
    timeout = bound+300
    assert timeout <= 43200
    spec = {key:template[key] for key in ('account','model_files','offline_bootstrap','gate_archive','gate_members','profile_steps','seed','batch_size','latent_window')}
    assert spec['account'] == 'lquangnhtt'
    spec.update(cache=full_cache,source_hashes={name:sha(path) for name,path in files.items()},
        test_modules=prep['test_modules'],expected_tests=prep['tests'],worker_deadline_seconds=bound)
    progress('PRE-STEP v22/full train-cache immutable binding: authority=v22 F0 and amendment-2; duplicate check=all 21 COMPLETE original EC/audio collections, 570 distinct sources/3990 variants, no prior full-cache job; account=lquangnhtt CPU/GPU=0. Bind unchanged certified resolver and full-support guard, retain all hashes and original owner paths; no new encoding, audio download, training or metric.')
    dest.mkdir(parents=True,exist_ok=False)
    entry = 'import time\nsession_started=time.monotonic()\nfrom offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nsys.path[:0]=["tests/v21","tests/v22"]\nfrom full_train_cache_worker_v22 import main\nmain(bundle["spec"],session_started)'
    job = access['jobs'][0]
    folder = pack('full-train-cache-v22','lquangnhtt',files,entry,spec,timeout=timeout,kernels=job['source_refs'],datasets=job['datasets'])
    record = dict(utc=utc(),status='BOUND_COMPLETE_ORIGINAL_TRAIN_CACHE_CPU_AUDIT',folder=str(folder),
        original_preparation=prep_path,access_plan=access_pin,original_io_profile=pin(successful/'collected/f0-cache-io/result.json'),
        original_owners=evidence,sources=570,samples=3990,partitions=21,expected_tests=39,
        timeout_seconds=timeout,worker_bound_seconds=bound,
        bound_rule='2 * observed eight-source verification time * 570/8 + 900 seconds + twice measured loader steps, rounded to minute; 300-second finalization margin',
        new_jobs=0,model_calls=0,metric_calls=0,gpu_hours=0,
        launch_gate='Verify private recipient input access for the exact committed 42-owner plan before sole CPU submission.')
    (dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
    shutil.copyfile(__file__,dest/Path(__file__).name)
    progress('RESULT v22/full train-cache immutable binding: complete original source support, CPU timeout='+str(timeout)+'s; evidence='+str(dest/'receipt.json'))
    checkpoint('v22 bind complete original train-cache CPU audit',
        'Verify exact private recipient input plan and first-submit full-train-cache-v22 once; use successful full-cache result and timing to bind matched FGD/DFT within fresh quota.',[dest,folder])
    print(json.dumps(dict(folder=str(folder),timeout_seconds=timeout,sources=570)),flush=True)


if __name__ == '__main__':
    main()
