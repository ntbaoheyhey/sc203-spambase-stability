"""Apply a bounded, audited SC203 group-sharing batch from a committed inventory."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from types import SimpleNamespace

sys.path[:0] = ['.qa/v21/scripts', 'scripts/v21', 'scripts/v20', 'scripts/v16']
from sc203_group_access import BASE, GROUP, GROUP_RECEIPT, put, operate, bounded_mutex
from phase_r_step import checkpoint, progress, read, reenter, sha, utc
from remote_v20c import Session, ACCOUNTS
import common


def prior_success(ref, mode):
    for path in sorted(BASE.glob('**/result.json'), reverse=True):
        result = read(path)
        if result.get('resource', {}).get('ref') != ref:
            continue
        expected = 'SC203_GROUP_IAM_VERIFIED' if mode == 'share' else 'RECIPIENT_PRIVATE_METADATA_VERIFIED'
        if result.get('status') == expected and (mode=='share' or result.get('account')=='cementtttt'):
            return path
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['share','verify'])
    parser.add_argument('owner', choices=ACCOUNTS)
    parser.add_argument('--limit', type=int, default=15)
    parser.add_argument('--kind', choices=['kernels','datasets'], default='kernels')
    args = parser.parse_args()
    docs = reenter()
    inventories = [p for p in BASE.glob('v2-inventory-'+args.owner+'-*/result.json')
                   if read(p).get('status')=='SC203_OWNED_INVENTORY_COMPLETE']
    assert inventories, 'Missing complete owner inventory'
    pin = sorted(inventories)[-1]
    assert subprocess.check_output(['git','show','HEAD:'+str(pin)]) == pin.read_bytes()
    rows = [row for row in read(pin)['resources'] if row['kind']==args.kind]
    rows = [row for row in rows if prior_success(row['ref'],args.mode) is None]
    if args.mode=='verify':
        rows = [row for row in rows if prior_success(row['ref'],'share')]
    rows = rows[:args.limit]
    if not rows:
        print(json.dumps(dict(status='NO_PENDING_GROUP_RESOURCES',owner=args.owner,kind=args.kind,mode=args.mode)),flush=True)
        return
    dest = BASE/('batch-'+args.mode+'-'+args.owner+'-'+utc().replace(':',''))
    dest.mkdir(parents=True,exist_ok=False)
    os.environ['KAGGLE_CONFIG_DIR'] = str(Path.home()/'.config/sc203')
    progress('PRE-STEP group/'+args.mode+' batch: authority=AUTHORIZATION.md additional-accounts/group amendment; exact user group='+GROUP+'; duplicate check=committed inventory plus previous IAM/readback receipts; owner='+args.owner+', account='+(args.owner if args.mode=='share' else 'cementtttt')+', GPU=0; items='+str(len(rows))+'.')
    records = []
    for index, row in enumerate(rows):
        common.stop()
        assert shutil.disk_usage('.').free>=50_000_000_000
        sub = dest/(str(index).zfill(3)+'-'+row['ref'].split('/')[1])
        sub.mkdir()
        account = args.owner if args.mode=='share' else 'cementtttt'
        record = dict(utc=utc(), mode=args.mode, account=account, ref=row['ref'],
                      kind=row['kind'], group=GROUP, permission_writes=0, new_jobs=0, metric_calls=0)
        session = guard = None
        try:
            allowed = {'GetKernel','GetDataset','GetIamPolicy'}
            if args.mode=='share':
                allowed.add('SetIamPolicy')
                guard = bounded_mutex('remote-read-'+account)
            session = Session(account,sub/'transport',allowed,read_only_account_lock=args.mode!='share')
            session.operation='sc203_group_'+args.mode
            with session.api.build_kaggle_client() as client:
                record.update(operate(client,SimpleNamespace(mode=args.mode,account=account,
                    kind=row['kind'],ref=row['ref']),sub,record))
            if args.mode=='verify':
                original = read(prior_success(row['ref'],'share'))
                assert record['resource']==original['resource'], 'Recipient read differs from owner identity/version/source'
        except BaseException as exc:
            record.update(status='PARKED_GROUP_OPERATION', error_type=type(exc).__name__,
                          http_status=getattr(exc,'status',None),message=common.redact(str(exc)))
        finally:
            if session:
                session.close()
            if guard:
                guard.close()
        put(sub/'result.json',record)
        records.append(dict(ref=row['ref'],status=record['status'],permission_writes=record['permission_writes'],
                            receipt=str(sub/'result.json'),sha256=sha(sub/'result.json')))
        print(json.dumps(records[-1]),flush=True)
        if record['status']=='PARKED_GROUP_OPERATION':
            with Path('docs/v21/BLOCKED.md').open('a') as stream:
                stream.write('\n## '+utc()+' — SC203 group batch action parked\n\n- Item: '+row['ref']+'.\n- Evidence: `'+str(sub/'result.json')+'`.\n- Attempts: one audited '+args.mode+' operation; inspect before retry.\n- Next alternative: diagnose IAM/platform capability; retain original resources and continue independent SC203 work.\n- User decision: only if a platform membership/permission constraint remains.\n')
            # Do not repeat a failing remote endpoint across the rest of a batch.
            break
    summary = dict(utc=utc(),mode=args.mode,owner=args.owner,kind=args.kind,group=GROUP,
                   inventory=dict(path=str(pin),sha256=sha(pin)),documents=docs,records=records,
                   permission_writes=sum(r['permission_writes'] for r in records),new_jobs=0,metric_calls=0)
    put(dest/'summary.json',summary)
    shutil.copyfile(__file__,dest/Path(__file__).name)
    shutil.copyfile('.qa/v21/scripts/sc203_group_access.py',dest/'sc203_group_access.py')
    progress('RESULT group/'+args.mode+' batch: '+str(len(records))+' resources processed; evidence='+str(dest/'summary.json'))
    paths=[dest]
    if any(r['status']=='PARKED_GROUP_OPERATION' for r in records):
        paths.append('docs/v21/BLOCKED.md')
    checkpoint('v21 group '+args.mode+' batch '+args.owner,
        'Continue remaining private SC203 group grants and recipient verification; preserve existing collectors and Phase R gates.',paths)
    print(json.dumps(dict(receipt=str(dest/'summary.json'),processed=len(records),owner=args.owner,mode=args.mode)),flush=True)


if __name__=='__main__':
    main()
