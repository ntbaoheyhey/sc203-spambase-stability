"""Prepare one explicit private recipient plan for all original train owners."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

sys.path.insert(0, 'scripts/v21')
from phase_r_step import reenter, progress, checkpoint, read, sha, utc


def pin(path):
    path = Path(path)
    assert subprocess.check_output(['git', 'show', 'HEAD:' + str(path)]) == path.read_bytes(), str(path)
    return dict(path=str(path), sha256=sha(path))


def main():
    reenter()
    root = Path('outputs/v16_20261108T162135Z')
    base = root/'v20b'
    dest = root/'v22/full-cache-access-v1'
    assert not dest.exists()
    owners = {}
    for folder in sorted(base.glob('train-ec-*-v22')):
        if not (folder/'spec.json').exists():
            continue
        status = read(folder/'latest-status.json').get('status') if (folder/'latest-status.json').exists() else None
        if status in ('ERROR', 'CANCELLED', 'CANCEL_ACKNOWLEDGED'):
            continue
        spec = read(pin(folder/'spec.json')['path'])
        inputs = read(pin(folder/'inputs.json')['path'])
        part = inputs['partition']
        assert part not in owners, 'Ambiguous original EC owner'
        assert len(spec['kernels']) == 1 and not spec['gpu']
        owners[part] = dict(index=part, audio_ref=spec['kernels'][0], ec_ref=spec['ref'],
            ec_folder=str(folder), ec_spec=pin(folder/'spec.json'), ec_inputs=pin(folder/'inputs.json'),
            source_ids=inputs['cache']['source_ids'])
    assert set(owners) == set(range(1,22)), 'Wait for all unique prepared EC owners'
    sources = [s for owner in owners.values() for s in owner['source_ids']]
    assert len(sources) == len(set(sources)) == 570
    refs = sorted({r for owner in owners.values() for r in (owner['audio_ref'],owner['ec_ref'])})
    assert len(refs) == 42
    datasets = read(pin(base/'f0-cache-io-r1-v22/spec.json')['path'])['datasets']
    progress('PRE-STEP v22/full-cache private access plan: authority=v22 F0 and private SC203 input reuse; duplicate check=21 distinct original partitions and 570 source IDs; account=lquangnhtt CPU/GPU=0. Preserve all original owners; prepare read access only, with no permission write or new job.')
    dest.mkdir(parents=True, exist_ok=False)
    plan = dict(jobs=[dict(account='lquangnhtt', folder='VERIFICATION_ONLY_NO_JOB', source_refs=refs, datasets=datasets)],
        private_only=True, sources=570, partitions=[owners[i] for i in sorted(owners)],
        original_executor=pin(root/'v22/full-train-cache-execution-preparation-v1/receipt.json'))
    path = dest/'access-plan.json'
    path.write_text(json.dumps(plan,indent=2)+'\n')
    record = dict(utc=utc(),status='PREPARED_ORIGINAL_FULL_CACHE_PRIVATE_ACCESS',plan=dict(path=str(path),sha256=sha(path)),
        foreign_owner_indices=[i for i,r in enumerate(refs) if r.split('/')[0] != 'lquangnhtt'],
        own_owner_indices=[i for i,r in enumerate(refs) if r.split('/')[0] == 'lquangnhtt'],
        sources=570,partitions=21,permission_writes=0,new_jobs=0,model_calls=0,metric_calls=0,gpu_hours=0)
    (dest/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')
    shutil.copyfile(__file__,dest/Path(__file__).name)
    progress('RESULT v22/full-cache private access plan: 42 unique original owners; evidence='+str(dest/'receipt.json'))
    checkpoint('v22 prepare full-cache original owner access',
        'Grant only missing private read access to original foreign-owned cache outputs; finish sole EC owners, then verify complete recipient inputs and bind full-cache CPU audit.',[dest])
    print(json.dumps(record),flush=True)


if __name__ == '__main__':
    main()
