"""Metadata-only Phase A reservations, including every failed attempt in full."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path


def validate(plan, attempts, extras):
    assert plan['n_configs']==62 and plan['quality_numbers_read']==0
    definitions={j['index']:j for j in plan['jobs']};groups=defaultdict(list)
    total=float(plan['pilot_charge_quota_hours'])
    for name,row in attempts:
        index=row['phase_a_contract']['job_index'];assignment=definitions[index]
        assert row['account']==assignment['account'] and row['timeout_s']==assignment['timeout_s']
        assert row['config_ids']==[c['id'] for c in assignment['configs']]
        assert row['attempt'] in [1,2,3]
        total+=row['timeout_s']/3600;groups[index].append((name,row))
    assert set(groups)==set(definitions),'Complete Phase A allocation required'
    current=[]
    for index,rows in sorted(groups.items()):
        rows.sort(key=lambda r:r[1]['attempt'])
        assert [r['attempt'] for _,r in rows]==list(range(1,len(rows)+1)),'Duplicate or missing attempt'
        for (old_name,old),(name,new) in zip(rows,rows[1:]):
            retry=new['phase_a_retry']
            assert old['status']=='ERROR' and old.get('end_utc'),'Previous attempt not terminal'
            assert old.get('failure_class')=='CODE'
            assert retry['previous_job']==old_name and retry['previous_script_sha256']==old['script_sha256']
            assert retry['no_completed_audio'] is True,'Partial output must be reused, not rerendered'
        current.append(rows[-1][0])
    for row in extras:
        assert row['timeout_s']/3600==row['phase_a_extra']['cap_quota_hours']
        total+=row['phase_a_extra']['cap_quota_hours']
    return dict(current_jobs=current,total_cap_quota_hours=total,attempt_count=len(attempts),extra_jobs=len(extras),
                project_quota_cap=None,compute_policy='REQUEST_v25j_FOCUS.md: actual quota and concurrent slots only',
                charge_rule='every attempt full timeout cap, plus pilot conservative charge and extra GPU fixtures')


def load(root=Path('.')):
    root=Path(root);plan_path=root/'outputs/v25/jobs/a-projection-r1/collected/a-projection/result.json'
    digest=hashlib.sha256(plan_path.read_bytes()).hexdigest();plan=json.loads(plan_path.read_text())
    attempts=[];extras=[];jobs=root/'outputs/v25/jobs'
    for path in sorted(jobs.glob('*/manifest.json')):
        row=json.loads(path.read_text())
        if row.get('phase_a_contract',{}).get('sha256')==digest:
            if row.get('phase_a_retry'):
                retry=row['phase_a_retry'];p=root/retry['inventory_path']
                assert hashlib.sha256(p.read_bytes()).hexdigest()==retry['inventory_sha256']
                inventory=json.loads(p.read_text())
                assert inventory['job']==retry['previous_job'] and inventory['no_completed_audio']
                assert inventory['script_sha256']==retry['previous_script_sha256']
            attempts.append((path.parent.name,row))
        if row.get('phase_a_extra',{}).get('projection_sha256')==digest:extras.append(row)
    result=validate(plan,attempts,extras)
    result.update(plan=plan,projection_sha256=digest,paths=[jobs/name/'manifest.json' for name in result['current_jobs']])
    return result
