"""Move only W3 shards5-7 before submission; retain scientific bundle and IDs."""
from datetime import datetime,timezone
from pathlib import Path
import hashlib,json,shutil,subprocess
from prepare_t0 import unpack
from prepare_a_repair import rebind
from prepare_ear_pair import sha


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free>=50_000_000_000
    rows=subprocess.check_output(['ps','-axo','pid,command'],text=True).splitlines()
    assert not any('Python' in r and 'scripts/v25/dispatch_mentor_cpu.py --watch' in r for r in rows)
    owner='sirvesta128'
    receipt=Path('outputs/v25/provenance/mentor-w3-sirvesta128-r1.json')
    assets=json.loads(receipt.read_text())
    runtime_path=Path('outputs/v25/provenance/w3_metric_inputs_sirvesta128.json')
    runtime=json.loads(runtime_path.read_text())
    assert assets['private_verified'] and assets['state']=='PRIVATE_VERIFIED' and assets['owner']==owner
    refs=[r['ref'] for r in runtime['rows'] if r['private_verified'] and r['metadata_read']]
    assert len(refs)==2 and all(r.startswith(owner+'/sc203-') for r in refs) and not runtime['sharing_changes']
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    moved=[]
    for part in [5,6,7]:
        original=Path('outputs/v25/jobs')/f'w3-score-p{part}-r1'
        row=json.loads((original/'manifest.json').read_text())
        name=f'w3-score-p{part}-{owner}-r1'
        target=original.parent/name
        if row['status']=='SUPERSEDED_PRE_SUBMIT':
            assert row['superseded_by']==name and target.exists()
            continue
        assert row['status']=='PREPARED' and not row.get('start_utc') and not target.exists()
        bundle=unpack(original/'run.py')
        assert all(hashlib.sha256(v.encode()).hexdigest()==row['source_hashes'][k] for k,v in bundle['files'].items())
        before=json.loads(json.dumps(bundle['spec']))
        ref=owner+'/sc203-v25-'+name
        bundle['spec'].update(job=name,account=owner,kernel_ref=ref,code_commit=commit)
        bundle['spec']['offline_bootstrap']['account']=owner
        for key,value in before.items():
            if key not in ['job','account','kernel_ref','code_commit','offline_bootstrap']:
                assert bundle['spec'][key]==value
        assert {k:v for k,v in bundle['spec']['offline_bootstrap'].items() if k!='account'}=={k:v for k,v in before['offline_bootstrap'].items() if k!='account'}
        updated=dict(row)
        updated.update(account=owner,kernel_ref=ref,code_commit=commit,created_utc=datetime.now(timezone.utc).isoformat(),
            inputs=row['inputs']+[dict(ref=str(p),sha256=sha(p)) for p in [receipt,runtime_path]],
            migration=dict(origin_job=original.name,origin_script_sha256=sha(original/'run.py'),
                transport_receipt=str(receipt),transport_receipt_sha256=sha(receipt),
                scientific_sources_unchanged=True,entries_unchanged=True))
        meta=json.loads((original/'kernel-metadata.json').read_text())
        meta.update(id=ref,title='SC203 v25 '+name,dataset_sources=[assets['ref'],*refs],kernel_sources=[])
        target.mkdir();shutil.copy2(original/'run.py',target/'run.py')
        rebind(target,bundle,updated,meta)
        assert updated['source_hashes']==row['source_hashes']
        row.update(status='SUPERSEDED_PRE_SUBMIT',superseded_by=name,
            migration_reason='Verified owner-local W3 mentor assets; no inference or score repeated')
        (original/'manifest.json').write_text(json.dumps(row,indent=2)+'\n')
        moved.append(name)
    print(json.dumps(dict(migrated=moved,scientific_changes=0)))


if __name__=='__main__':main()
