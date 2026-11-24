"""Summarize existing group receipts without remote calls or credential output."""
import argparse
import collections
import json
from pathlib import Path
import shutil
import sys

sys.path[:0]=['.qa/v21/scripts','scripts/v21','scripts/v20','scripts/v16']
from sc203_group_access import BASE,GROUP,GROUP_RECEIPT,put
from phase_r_step import checkpoint,progress,read,reenter,sha,utc
from remote_v20c import ACCOUNTS

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--checkpoint',action='store_true')
args=parser.parse_args()
docs=reenter() if args.checkpoint else {}
profiles=read(Path.home()/'.config/sc203/kaggle-profiles.json')['accounts']
assert set(ACCOUNTS)<=set(profiles)
storage=[]
for account in ACCOUNTS:
    filename=profiles[account]['token_file']
    assert Path(filename).name==filename
    credential=Path.home()/'.config/sc203'/filename
    assert credential.stat().st_mode&0o077==0
    storage.append(dict(account=account,owner_only=True))
receipts=[]
for path in sorted(BASE.glob('**/result.json')):
    try:
        value=read(path)
    except json.JSONDecodeError:
        continue
    value['_path']=str(path);receipts.append(value)
members={r['username'] for r in read(GROUP_RECEIPT)['memberships']}
summary=[]
for account in ACCOUNTS:
    inventories=[r for r in receipts if r.get('account')==account and r.get('status') in
                 ['SC203_OWNED_INVENTORY_COMPLETE','SC203_OWNED_RESOURCE_INVENTORY']]
    inventory=max(inventories,key=lambda r:r['utc']) if inventories else None
    item=dict(account=account,in_group=account in members,credential_owner_only=True,
              inventory_complete=bool(inventory),inventory=inventory['_path'] if inventory else None)
    for kind in ['datasets','kernels']:
        expected={r['ref'] for r in inventory['resources'] if r['kind']==kind} if inventory else set()
        granted={r['resource']['ref'] for r in receipts if r.get('status')=='SC203_GROUP_IAM_VERIFIED'
                 and r.get('resource',{}).get('kind')==kind and r['resource']['ref'].split('/')[0]==account}
        verified={r['resource']['ref'] for r in receipts if r.get('status')=='RECIPIENT_PRIVATE_METADATA_VERIFIED'
                  and r.get('resource',{}).get('kind')==kind and r['resource']['ref'].split('/')[0]==account}
        item[kind]=dict(inventoried=len(expected),group_verified=len(granted),recipient_verified=len(verified),
                        remaining=sorted(expected-granted))
    summary.append(item)
result=dict(utc=utc(),group=GROUP,group_url='https://www.kaggle.com/work?group='+GROUP,
            group_id=5657558,group_identity_evidence=str(BASE/'v2-share-aajayagh-2026-11-11T015526.569699+0000/result.json'),
            accounts=summary,documents=docs,remote_calls=0)
if args.checkpoint:
    dest=BASE/('snapshot-'+utc().replace(':',''));dest.mkdir(exist_ok=False)
    put(dest/'summary.json',result)
    shutil.copyfile(__file__,dest/Path(__file__).name)
    note='User-confirmed group URL: `https://www.kaggle.com/work?group=sc203-sonicmaster`.'
    auth=Path('docs/v20/AUTHORIZATION.md')
    if note not in auth.read_text():
        with auth.open('a') as stream:
            stream.write('\n'+note+' Verified IAM group ID `5657558`; the screenshot remains reference material only. Apply private notebook Editor and dataset Viewer group grants, preserving existing bindings/owners/versions. The two new accounts are members; `tietietie` was absent from the membership receipt. No invitations or membership edits are inferred.\n')
    with Path('docs/v21/KAGGLE_SHARING.md').open('a') as stream:
        stream.write('\n## '+utc()+' — SC203 group coverage checkpoint\n\nUser-confirmed group: `'+GROUP+'`, IAM ID `5657558`. Owner policy readback and a new member read succeeded for the first kernel; dataset Viewer IAM also succeeds. The earlier dataset IAM limitation is resource-specific historical evidence. Numbered SDK list pages use resource refs as identities because kernel list IDs/versions/privacy may be omitted; every write uses fresh Get metadata. Exact counts and pending refs: `'+str(dest/'summary.json')+'`.\n\n| Account | In group | Datasets granted / inventoried | Notebooks granted / inventoried | Recipient reads |\n|---|---|---|---|---|\n')
        for row in summary:
            stream.write('| '+row['account']+' | '+str(row['in_group'])+' | '+str(row['datasets']['group_verified'])+'/'+str(row['datasets']['inventoried'])+' | '+str(row['kernels']['group_verified'])+'/'+str(row['kernels']['inventoried'])+' | '+str(row['datasets']['recipient_verified']+row['kernels']['recipient_verified'])+' |\n')
    progress('PRE-STEP/RESULT group receipt reconciliation: authority=explicit additional-accounts/group request; duplicate check=stored owner/recipient receipts and owner-only credential modes; account=none/GPU=0; evidence='+str(dest/'summary.json'))
    checkpoint('v21 SC203 group coverage checkpoint','Complete pending group grants and recipient readback; retain original Phase R collectors, polling and scientific gates.',[dest,auth,'docs/v21/KAGGLE_SHARING.md'])
print(json.dumps([{k:v for k,v in row.items() if k not in ['inventory','datasets','kernels']}|
    {kind:{k:v for k,v in row[kind].items() if k!='remaining'} for kind in ['datasets','kernels']}
    for row in summary],indent=2),flush=True)
