"""Resume ten unmeasured W5 identities on a verified owner-local private copy."""
import ast,base64,hashlib,json,re,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_t0 import unpack
from prepare_ear_pair import sha


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    original=Path('outputs/v25/jobs/w5-domains-phase-r-sirvesta128-r1')
    failed=json.loads((original/'manifest.json').read_text())
    assert failed['status']=='ERROR' and failed['failure_class']=='platform_dns_before_worker_science'
    assert not failed['outputs'],'Do not repeat any measured source'
    receipt=Path('outputs/v25/provenance/mentor-w5-clean-cementtttt-r1.json')
    transport=json.loads(receipt.read_text());owner='cementtttt'
    assert transport['state']=='PRIVATE_VERIFIED' and transport['private_verified']
    assert transport['owner']==owner and not transport['sharing_changes']
    assert transport['mac_audio_bytes']==transport['mac_model_bytes']==0
    bundle=unpack(original/'run.py');before=json.loads(json.dumps(bundle['spec']))
    assert len(before['sources'])==10
    pins={r['path']:r for r in transport['pins']}
    assert len(pins)==10
    for row in before['sources']:
        pin=pins[row['path_suffix']]
        assert pin['sha256']==row['sha256'] and pin['bytes']==row['bytes']
        assert pin['source_ref']+'/'+pin['path']==row['ref']
    for name,source in bundle['files'].items():
        assert hashlib.sha256(source.encode()).hexdigest()==failed['source_hashes'][name]
    job='w5-domains-phase-r-cementtttt-r1';ref=owner+'/sc203-v25-'+job
    folder=original.parent/job;assert not folder.exists()
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    bundle['spec'].update(job=job,account=owner,kernel_ref=ref,code_commit=commit)
    assert {k:v for k,v in bundle['spec'].items() if k not in ['job','account','kernel_ref','code_commit']}=={
        k:v for k,v in before.items() if k not in ['job','account','kernel_ref','code_commit']}
    blob=base64.b64encode(zlib.compress(json.dumps(bundle).encode(),9)).decode()
    source=re.sub(r'BLOB="[A-Za-z0-9+/=]+"',lambda _: 'BLOB="'+blob+'"',(original/'run.py').read_text(),count=1)
    ast.parse(source);folder.mkdir();(folder/'run.py').write_text(source)
    meta=json.loads((original/'kernel-metadata.json').read_text())
    meta.update(id=ref,title='SC203 v25 '+job,dataset_sources=[transport['ref']],kernel_sources=[])
    manifest=dict(account=owner,kernel_ref=ref,code_commit=commit,
        inputs=failed['inputs']+[dict(ref=str(receipt),sha256=sha(receipt))],
        source_hashes=failed['source_hashes'],script_sha256=sha(folder/'run.py'),outputs=[],
        start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,status='PREPARED',failure_cause=None,
        timeout_s=failed['timeout_s'],attempt=2,code_attempt=1,
        created_utc=datetime.now(timezone.utc).isoformat(),result_path=failed['result_path'],
        collect_roots=failed['collect_roots'],source_ids=failed['source_ids'],
        budget_scope=failed['budget_scope'],threshold_fitting=False,method_selection=False,reserve_accessed=False,
        active_gpus=1,allocated_gpus=2,recovery=dict(origin_job=original.name,
            origin_status='ERROR',failure_class=failed['failure_class'],scientific_sources_unchanged=True,
            source_ids_unchanged=True,transport_receipt_sha256=sha(receipt)))
    for name,value in [('manifest.json',manifest),('kernel-metadata.json',meta)]:
        (folder/name).write_text(json.dumps(value,indent=2)+'\n')
    failed['recovery_job']=job
    (original/'manifest.json').write_text(json.dumps(failed,indent=2)+'\n')
    print(json.dumps(dict(job=job,n_sources=10,status='PREPARED',scientific_changes=0)))


if __name__=='__main__':main()
