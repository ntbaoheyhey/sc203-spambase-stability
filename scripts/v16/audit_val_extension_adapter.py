"""Metadata boundary checks; dummy hashes are never an official audio manifest."""
from common import *
import copy
from b1_official_plan import load_plan
from b1_val_extension import combine,PLAN
from audit_val_normalizer_coverage import diagnose
from b1_val_trial_journal import TrialJournal


def main():
    ctx=launch('val-extension-adapter-audit',__file__,parameters=dict(metadata_only=True,dummy_hash_controls=True,metrics=0,new_gpu_hours=0))
    dest=OUT/'val-extension-adapter-audit';dest.mkdir()
    base=load_plan('validation');original=copy.deepcopy(base);plan=read(PLAN)
    old={r['source_id']:r for r in base['rows']};rows=[]
    for r in plan['added']:
        row=copy.deepcopy(old[r['source_id']]);row.update(sample_id=r['id'],prompt=r['prompt'],
            attributes=r['specifics'],group={1:'Single',2:'Double'}[len(r['specifics'])],device='MPS float32')
        for b,p in row['audio'].items():
            p['path']=str(OUT/'local-only/val-extension-adapter-audit'/(r['id']+'_'+b+'.wav'))
            if b!='clean':p['sha256']='0'*64
        rows.append(row)
    checks=[]
    merged=combine(base,plan,rows)
    checks.append(dict(name='same_64_sources_72_samples_old_rows_unchanged',passed=
        base==original and merged['rows'][:64]==base['rows'] and len(merged['rows'])==72 and
        {r['source_id'] for r in merged['rows']}==set(old)))
    checks.append(dict(name='original_25_fitting_partitions_have_all_normalizers',passed=
        not any(r['missing_normalizers'] for r in diagnose(merged['selection_rows'],plan['folds']))))
    for label,key,value in [('test_split','official_split','test'),('other_source','source_id','999999999'),
        ('changed_prompt','prompt','different'),('changed_fold','outer_fold',(rows[0]['outer_fold']+1)%5)]:
        changed=copy.deepcopy(rows);changed[0][key]=value
        try:combine(base,plan,changed);passed=False
        except ValueError:passed=True
        checks.append(dict(name='reject_'+label,passed=passed))
    for label,changed in [('duplicate',rows[:-1]+[rows[0]]),('reordered',list(reversed(rows)))]:
        try:combine(base,plan,changed);passed=False
        except ValueError:passed=True
        checks.append(dict(name='reject_'+label,passed=passed))
    changed=copy.deepcopy(rows);changed[0]['audio']['clean']['sha256']='0'*64
    try:combine(base,plan,changed);passed=False
    except ValueError:passed=True
    checks.append(dict(name='reject_changed_clean_source',passed=passed))
    # No journal constructor or trial allocation is called. Check the adapter's
    # counts serialization with an explicitly invented in-memory state only.
    journal=object.__new__(TrialJournal)
    journal.state=dict(slots=[dict(fold=0,status='COMPLETE'),dict(fold=1,status='FAIL'),dict(fold=2,status='INTENT')])
    counts=journal.counts()
    checks.append(dict(name='official_adapter_reports_actual_allocated_count_and_scope',passed=
        counts['allocated']==counts['real_trials']==3 and counts['scope']=='official_val' and
        counts['complete']==counts['failed']==counts['pending']==1))
    result=dict(utc=now(),status='PASS' if all(c['passed'] for c in checks) else 'FAIL',checks=checks,
        real_trials=0,official_audio_read=False,metrics_computed=False,dummy_hashes_published_as_audio=False,
        models_loaded=False,new_gpu_hours=0,sources=[artifact('scripts/v16/b1_val_extension.py'),artifact('scripts/v16/b1_val_trial_journal.py')])
    put(dest/'result.json',result);record(ctx,'v16_val_extension_adapter_audit',[dest/'result.json'],status=result['status'],split='metadata_controls')
    print(json.dumps(result))
    assert result['status']=='PASS'


if __name__=='__main__':main()
