"""Immutable E2m pilot checkpoint reuse; no audio or model computation."""
import hashlib,json

FIELDS=('source_id','substrate','case','injection_code','level','view','swapped')


def key(row):return tuple(row[k] for k in FIELDS)


def load_resume(spec,out):
    resume=spec['resume'];assert spec['code']=='E2m' and spec.get('phase')=='pilot'
    for name,text in resume['files'].items():
        assert hashlib.sha256(text.encode()).hexdigest()==resume['file_hashes'][name]
    records=[json.loads(line) for line in resume['files']['records.jsonl'].splitlines()]
    assert len(records)==resume['expected_rows']==113
    index={key(r):r for r in records};assert len(index)==len(records)
    for r in records:
        assert r['source_id'] in spec['source_ids'] and r['substrate'] in ['C','Cv'] and r['view']=='whole'
    checkpoint=json.loads(resume['files']['checkpoint.json'])
    completed=set(checkpoint['completed_sources'])
    assert len(completed)==1 and completed<=set(spec['source_ids'])
    assert checkpoint['code']=='E2m' and checkpoint['n_records']==70
    assert all(sum(r['source_id']==sid for r in records)==70 for sid in completed)
    (out/'records.jsonl').write_text(resume['files']['records.jsonl'])
    (out/'resume.json').write_text(json.dumps({k:v for k,v in resume.items() if k!='files'},indent=2)+'\n')
    timings=[dict(source_id=sid,wall_s=None,timing_scope='prior checkpoint lacks per-source duration',
                  prior_checkpoint_wall_s=checkpoint['wall_s']) for sid in sorted(completed)]
    return records,index,completed,timings


def retained_matches(row,slot,frames,transport):
    assert row['candidate_slot']==slot and row['common_frames']==frames and row['transport']==transport
    return True
