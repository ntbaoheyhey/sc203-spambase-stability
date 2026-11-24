"""Prepare one diagnosed recovery and two never-submitted original partitions."""
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

sys.path[:0] = ['scripts/v21', 'scripts/v20']
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from pack_job import BASE, pack

def pin(path):
    path=Path(path)
    assert subprocess.check_output(['git','show','HEAD:'+str(path)])==path.read_bytes(), str(path)
    return dict(path=str(path),sha256=sha(path))

def main():
    reenter()
    root=BASE.parent
    dest=root/'v22/native-train-jobs-v2'
    assert not dest.exists()
    compatibility=pin(root/'v22/native-mono-compatibility-v1/receipt.json')
    original=BASE/'train-audio-p04-v22'
    assert read(pin(original/'metadata-collection.json')['path'])['status']=='ERROR'
    assert read(pin(original/'collected/train-audio/failure.json')['path'])['samples_completed']==0
    assert read(pin(BASE/'audio-shape-v22/submission.json')['path'])['invalid_kernels']
    progress('PRE-STEP v22/native train recovery preparation: authority=v22 5c diagnosed one-recovery rule, amendment-2 and fix-1; duplicate check=p04 ERROR/zero complete samples, p11/p17 never submitted, absent new owner names; account=lquangnhtt CPU/GPU=0. Preserve original attempts and pins. ERROR-owner mount was rejected; the recovery repeats only pinned pure-train shard retrieval inside Kaggle under the same ownership, never model/metric work. No Mac transfer. Recreated first-seen X must match its original receipt byte-for-byte.')
    dest.mkdir(parents=True)
    jobs=[]
    for part in (4,11,17):
        old=BASE/('train-audio-p%02d-v22'%part)
        meta=read(pin(old/'spec.json')['path'])
        spec=copy.deepcopy(read(pin(old/'inputs.json')['path']))
        if part!=4:
            assert not (old/'submission-intent.json').exists() and not (old/'submission.json').exists()
        old_package=root/('v22/train-audio-part21-preparation-v2/package' if part==4 else 'v22/train-audio-reuse-preparation-v1/package')
        files={name:str(old_package/name) for name in spec['source_hashes']}
        assert all(sha(files[name])==digest for name,digest in spec['source_hashes'].items())
        for module in ('fgd_audio_channels','fgd_train_audio','fgd_clean_cache'):
            files['sonic_panel/'+module+'.py']='src/sonic_panel/'+module+'.py'
        files.update({
            'tests/v21/test_fgd_clean_cache.py':'tests/v21/test_fgd_clean_cache.py',
            'tests/v22/test_fgd_audio_channels.py':'tests/v22/test_fgd_audio_channels.py',
            'sonic_v8/__init__.py':'src/sonic_v8/__init__.py',
            'sonic_v8/audio_io.py':'src/sonic_v8/audio_io.py',
            'native_train_entry_v22.py':'.qa/v21/scripts/native_train_entry_v22.py',
        })
        package=dest/('part-%02d'%part)/'package'
        for name,source in files.items():
            target=package/name
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source,target)
        worker='train_partition_audio_v22' if part==4 else 'train_partition_audio_reuse_v22'
        spec['test_modules'].append('test_fgd_audio_channels.NativeAudioTests')
        spec['expected_tests']+=4
        spec['native_compatibility']=dict(local_contracts=compatibility,worker=worker,prior_first_seen=[])
        if part==4:
            path=original/'collected/train-audio/108700_deg1/first-seen-X.json'
            spec['native_compatibility']['prior_first_seen']=[dict(
                original=pin(path),logical_path='train-audio/108700_deg1/first-seen-X.json',value=read(path),sha256=sha(path))]
        env=dict(os.environ,PYTHONPATH=os.pathsep.join([str(package.resolve()),str((package/'tests/v21').resolve()),str((package/'tests/v22').resolve())]))
        command=[str(Path('.qa/v14-device/bin/python').absolute()),'-m','unittest',*spec['test_modules']]
        tested=subprocess.run(command,cwd=package,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        (package.parent/'tests.log').write_text(tested.stdout.replace(str(Path.home()),'<HOME>'))
        assert tested.returncode==0 and ('Ran '+str(spec['expected_tests'])+' tests') in tested.stdout
        spec['source_hashes']={name:sha(path) for name,path in files.items()}
        name='train-audio-p%02d-%s-v22'%(part,'r1' if part==4 else 'mono')
        entry='from offline_bootstrap_worker import main as bootstrap\nbootstrap(bundle["spec"]["offline_bootstrap"])\nsys.path[:0]=["tests/v21","tests/v22"]\nfrom native_train_entry_v22 import main\nmain(bundle["spec"])'
        folder=pack(name,meta['account'],files,entry,spec,timeout=meta['timeout_s'],datasets=meta['datasets'],kernels=meta['kernels'])
        assert len(read(folder/'spec.json')['title'])<=50
        jobs.append(dict(folder=str(folder),account=meta['account'],partition=part,source_refs=meta['kernels'],datasets=meta['datasets'],
            prior_plan=pin(old/'spec.json'),recovery=part==4,expected_tests=spec['expected_tests'],expected_kaggle_download_bytes=spec['expected_download_bytes']))
    access=dict(jobs=[dict(account='lquangnhtt',folder='VERIFICATION_ONLY_NO_JOB',
        source_refs=sorted({r for j in jobs for r in j['source_refs']}),datasets=sorted({r for j in jobs for r in j['datasets']}))],prospective_jobs=jobs,private_only=True)
    (dest/'access-plan.json').write_text(json.dumps(access,indent=2)+'\n')
    receipt=dict(utc=utc(),status='PREPARED_NATIVE_COMPATIBLE_TRAIN_OWNERS',jobs=jobs,compatibility=compatibility,
        recovery_attempts_submitted=0,new_jobs=0,metric_calls=0,model_calls=0,gpu_hours=0,mac_audio_downloads=0,
        original_error_mount='Rejected by Kaggle; same revision and LFS identities retrieved inside the separately named CPU recovery',
        original_unsubmitted_plans='p11/p17 preserved as superseded operational plans; only new mono-compatible owners may be submitted',
        local_tooling_deviation='v1 resolved the Python executable symlink and bypassed its virtualenv, so local imports failed before any remote action. v2 preserves the venv executable path. Original failed test log/package retained.')
    (dest/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    shutil.copyfile(__file__,dest/Path(__file__).name)
    progress('RESULT v22/native train owners prepared: p04 recovery 28 tests; p11/p17 33 tests each; inherited first-seen X verification mandatory; evidence='+str(dest/'receipt.json'))
    checkpoint('v22 prepare native-compatible train extraction owners',
        'Verify native-train access plan, then submit p04-r1 and previously unsubmitted p11/p17 mono owners once; never submit their old unlaunched templates. Continue original EC owners and full cache consolidation.',
        [dest,root/'v22/native-train-jobs-v1',*[j['folder'] for j in jobs]])
    print(json.dumps(dict(status=receipt['status'],receipt=str(dest/'receipt.json'),jobs=jobs)),flush=True)

if __name__=='__main__':
    main()
