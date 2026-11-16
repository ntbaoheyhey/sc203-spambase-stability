"""Package immutable non-C W5 pins by their existing private owner."""
import ast,base64,hashlib,json,subprocess,zlib
from collections import defaultdict
from datetime import datetime,timezone
from pathlib import Path
from prepare_ear_pair import sha


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    bindings=Path('outputs/v25/provenance/w5_asset_bindings_v2.json')
    listing=Path('outputs/v25/provenance/w5_remote_listing_v2.json')
    inventory=Path('outputs/v25/cohorts/w5_inventory.json')
    b=json.loads(bindings.read_text());live=json.loads(listing.read_text());inv=json.loads(inventory.read_text())
    assert live['status']=='PRIVATE_LISTINGS_COMPLETE' and live['bindings_sha256']==sha(bindings)
    verified_refs={r['kernel_ref'] for r in live['rows'] if r['private_verified'] and r['all_expected_listed']}
    allowed={'aajayagh','lquangnhtt','sirvesta128','mnhcutephoomaique','vientaifjs','tietietie','cementtttt','tnpham1710'}
    pins={};clean={};bindings_count=0
    for kind,items in b['cohorts'].items():
        eligible=set(inv['cohorts'][kind]['eligible_sources'])
        assert not eligible&set(inv['protected_reserve_sources'])
        assert not eligible&set(inv['calibration_sources'])
        for item,row in items.items():
            assert row['official_split']=='train' and row['source_id'] in eligible
            ck=(kind,row['source_id']);digest=row['arms']['C']['sha256']
            assert clean.setdefault(ck,digest)==digest,'Clean aliases must have identical bytes'
            for arm in ['X','V','Cv','S']:
                pin=row['arms'][arm];ref=pin['kernel_ref'];owner,slug=ref.split('/')
                assert owner in allowed and slug.startswith('sc203-') and ref in verified_refs
                key=(ref,pin['path'])
                entry=dict(pin,source_id=row['source_id'],bindings=[])
                known=pins.setdefault(key,entry)
                assert all(known[k]==entry[k] for k in ['sha256','frames','source_id'])
                known['bindings'].append(dict(cohort=kind,item_id=item,source_id=row['source_id'],arm=arm))
                bindings_count+=1
    assert len(clean)==154 and bindings_count==1078*4
    owners=defaultdict(list)
    for (ref,_),pin in sorted(pins.items()):owners[ref.split('/')[0]].append(pin)
    files={'w5_input_audit_worker.py':Path('scripts/v25/w5_input_audit_worker.py').read_text(),
        'runlog.py':Path('src/v25/engine/runlog.py').read_text()}
    for name,source in files.items():ast.parse(source,filename=name)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    for owner,entries in sorted(owners.items()):
        job='w5-audit-inputs-'+owner+'-r1';folder=Path('outputs/v25/jobs')/job
        assert not folder.exists(),'Inspect existing package; never overwrite'
        refs=sorted({r['kernel_ref'] for r in entries})
        spec=dict(job=job,account=owner,kernel_ref=owner+'/sc203-v25-'+job,code_commit=commit,pins=entries,
            bindings_sha256=sha(bindings),inventory_sha256=sha(inventory),
            source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
        blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
        source='import base64,json,sys,zlib\nfrom pathlib import Path\nBLOB="'+blob+'"\n'
        source+="if __name__=='__main__':\n    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n"
        source+="    for n,s in b['files'].items():Path(n).write_text(s)\n    sys.path.insert(0,str(Path.cwd()))\n"
        source+="    from w5_input_audit_worker import main\n    main(b['spec'])\n"
        ast.parse(source);assert len(source.encode())<1_000_000
        folder.mkdir();(folder/'run.py').write_text(source)
        meta=dict(id=spec['kernel_ref'],title='SC203 '+job,code_file='run.py',language='python',kernel_type='script',
            is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=refs)
        manifest=dict(account=owner,kernel_ref=spec['kernel_ref'],code_commit=commit,
            inputs=[dict(ref=str(p),sha256=sha(p)) for p in [bindings,listing,inventory,Path('docs/v25/learn/W5.md')]],
            source_hashes=spec['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,
            gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,timeout_s=3600,attempt=1,
            created_utc=datetime.now(timezone.utc).isoformat(),result_path='w5-input-audit/result.json',
            collect_roots=['w5-input-audit'],n_files=len(entries),threshold_fitting=False,method_selection=False,
            reserve_accessed=False,budget_scope='mentor provenance only; no inference or scoring')
        for name,value in [('manifest.json',manifest),('kernel-metadata.json',meta)]:
            (folder/name).write_text(json.dumps(value,indent=2)+'\n')
        print(job,len(entries),'unique files; owner-local CPU; no local audio access')


if __name__=='__main__':main()
