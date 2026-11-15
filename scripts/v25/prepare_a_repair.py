"""Rebind unsubmitted packages and explicitly retry an empty failed allocation."""
import argparse,ast,base64,hashlib,json,shutil,subprocess,zlib
from datetime import datetime,timezone
from pathlib import Path
from prepare_t0 import unpack


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verified(job,rel):
    p=Path('outputs/v25/jobs')/job;m=json.loads((p/'manifest.json').read_text());source=p/'collected'/rel
    assert m['status']=='COMPLETE' and any(o['path']==str(source) and o['sha256']==sha(source) for o in m['outputs'])
    return source,json.loads(source.read_text())


def rebind(folder,bundle,manifest,meta):
    source=(folder/'run.py').read_text();tree=ast.parse(source)
    old=next(n.value.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='BLOB' for t in n.targets))
    for name,value in bundle['files'].items():
        if name.endswith('.py'):ast.parse(value,filename=name)
    source=source.replace(old,base64.b64encode(zlib.compress(json.dumps(bundle).encode(),9)).decode());ast.parse(source)
    (folder/'run.py').write_text(source)
    manifest.update(script_sha256=sha(folder/'run.py'),code_commit=bundle['spec']['code_commit'],
        source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in bundle['files'].items()})
    for name,value in [('manifest.json',manifest),('kernel-metadata.json',meta)]:(folder/name).write_text(json.dumps(value,indent=2)+'\n')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--failed-job',required=True);args=parser.parse_args()
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    proof,smoke=verified('a-fp16-smoke-aajayagh-r1','a-fp16-smoke/result.json')
    check,tests=verified('a-budget-tests-r1','a-budget-tests/result.json')
    assert smoke['all_pass'] and smoke['tests']==16 and smoke['core_sha256']==sha('src/v25/engine/core.py')
    assert tests['all_pass'] and tests['tests']==8
    root=Path('outputs/v25/jobs');parent=root/args.failed_job;m=json.loads((parent/'manifest.json').read_text())
    assert m['status']=='ERROR' and m['failure_class']=='CODE' and m.get('end_utc')
    assert m['attempt']<3
    inventory=Path('outputs/v25/provenance')/(parent.name+'-failed-output-inventory.json')
    receipt=json.loads(inventory.read_text());assert receipt['no_completed_audio'] and receipt['script_sha256']==m['script_sha256']
    new_name=parent.name.rsplit('-r',1)[0]+'-r'+str(m['attempt']+1)
    new_folder=root/new_name;assert not new_folder.exists()
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    repair=dict(result_path=str(proof),sha256=sha(proof),budget_tests_path=str(check),budget_tests_sha256=sha(check))
    # Charge the entire old cap again for the retry. Never reclaim uncertain time.
    from a_budget import load
    before=load();assert before['total_cap_quota_hours']+m['timeout_s']/3600<=32
    updated=[]
    for path in before['paths']:
        row=json.loads(path.read_text())
        if row['status']!='PREPARED':continue
        folder=path.parent
        if row.get('phase_a_repair')==repair:continue
        backup=Path('.qa/v25i_prepared_backups')/(folder.name+'-'+stamp);shutil.copytree(folder,backup)
        for p in folder.iterdir():
            if p.is_file():assert sha(p)==sha(backup/p.name)
        bundle=unpack(folder/'run.py');bundle['files']['core.py']=Path('src/v25/engine/core.py').read_text()
        bundle['spec']['code_commit']=commit;row['phase_a_repair']=repair
        rebind(folder,bundle,row,json.loads((folder/'kernel-metadata.json').read_text()));updated.append(folder.name)
    new_folder.mkdir();shutil.copy2(parent/'run.py',new_folder/'run.py')
    bundle=unpack(parent/'run.py');bundle['files']['core.py']=Path('src/v25/engine/core.py').read_text()
    ref=m['account']+'/sc203-v25-'+new_name;bundle['spec'].update(job=new_name,kernel_ref=ref,code_commit=commit)
    meta=json.loads((parent/'kernel-metadata.json').read_text());meta.update(id=ref,title='SC203 v25 '+new_name)
    retry={k:m[k] for k in ['account','inputs','timeout_s','result_path','collect_roots','phase_a_contract','phase','config_ids']}
    retry.update(kernel_ref=ref,outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
        status='PREPARED',failure_cause=None,attempt=m['attempt']+1,created_utc=datetime.now(timezone.utc).isoformat(),
        phase_a_repair=repair,phase_a_retry=dict(previous_job=parent.name,previous_script_sha256=m['script_sha256'],
            inventory_path=str(inventory),inventory_sha256=sha(inventory),no_completed_audio=True))
    rebind(new_folder,bundle,retry,meta)
    after=load();receipt_path=Path('outputs/v25/provenance')/(new_name+'-reservation.json')
    receipt_path.write_text(json.dumps({k:v for k,v in after.items() if k not in ['plan','paths']},indent=2)+'\n')
    print(json.dumps(dict(retry=new_name,rebound_unsubmitted=updated,total_cap_quota_hours=after['total_cap_quota_hours'])))


if __name__=='__main__':main()
