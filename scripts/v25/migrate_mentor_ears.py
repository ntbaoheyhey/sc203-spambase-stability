"""Move unsubmitted ear packages to verified owner-local assets; metadata only."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from prepare_a_repair import rebind
from prepare_t0 import unpack


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--account', choices=['tnpham1710'], required=True)
    args = p.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    receipt = Path('outputs/v25/provenance')/('mentor-basic-'+args.account+'-r1.json')
    transfer = json.loads(receipt.read_text())
    assert transfer['state'] == 'PRIVATE_VERIFIED' and transfer['private_verified']
    assert transfer['owner'] == args.account and transfer['mac_audio_bytes'] == 0
    wheels_path = Path('outputs/v25/provenance')/('wheels_'+args.account+'.json')
    wheels = json.loads(wheels_path.read_text())
    assert wheels['private_verified'] and wheels['ref'].startswith(args.account+'/sc203-')
    processes = subprocess.check_output(['ps','-axo','pid,command'], text=True).splitlines()
    assert not any('Python' in r and 'scripts/v25/dispatch_mentor_cpu.py --watch' in r for r in processes), 'Stop only local CPU dispatcher before atomic migration'
    commit = subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip()
    root = Path('outputs/v25/jobs')
    migrated = []
    for code in ['e6','e7','e8','e9']:
        original = root/('ear-pair-'+code+'-v2-r1')
        old = json.loads((original/'manifest.json').read_text())
        name = 'ear-pair-'+code+'-v2-'+args.account+'-r1'
        target = root/name
        if old['status'] == 'SUPERSEDED_PRE_SUBMIT':
            assert old['superseded_by'] == name and target.exists()
            continue
        assert old['status'] == 'PREPARED' and not old.get('start_utc')
        assert not target.exists()
        bundle = unpack(original/'run.py')
        assert all(hashlib.sha256(v.encode()).hexdigest() == old['source_hashes'][k] for k,v in bundle['files'].items())
        before = dict(bundle['spec'])
        ref = args.account+'/sc203-v25-'+name
        bundle['spec'].update(job=name, account=args.account, kernel_ref=ref, code_commit=commit)
        assert all(bundle['spec'][k] == v for k,v in before.items() if k not in ['job','account','kernel_ref','code_commit'])
        meta = json.loads((original/'kernel-metadata.json').read_text())
        meta.update(id=ref, title='SC203 v25 '+name,
                    dataset_sources=[wheels['ref'], transfer['ref']], kernel_sources=[])
        migrated_row = dict(old)
        migrated_row.update(account=args.account, kernel_ref=ref, code_commit=commit,
            created_utc=datetime.now(timezone.utc).isoformat(),
            inputs=old['inputs']+[dict(ref=str(q),sha256=sha(q)) for q in [receipt,wheels_path]],
            migration=dict(origin_job=original.name,origin_script_sha256=sha(original/'run.py'),
                transport_receipt=str(receipt),transport_receipt_sha256=sha(receipt),
                changed_fields=['job','account','kernel_ref','code_commit','input_mounts'],
                scientific_sources_unchanged=True))
        target.mkdir()
        shutil.copy2(original/'run.py', target/'run.py')
        rebind(target,bundle,migrated_row,meta)
        assert migrated_row['source_hashes'] == old['source_hashes']
        old.update(status='SUPERSEDED_PRE_SUBMIT',superseded_by=name,
            migration_reason='Verified private mentor assets at target owner; no measurement repeated')
        (original/'manifest.json').write_text(json.dumps(old,indent=2)+'\n')
        migrated.append(name)
    print(json.dumps(dict(migrated=migrated,private_assets=transfer['ref'],scientific_changes=0)))


if __name__ == '__main__':
    main()
