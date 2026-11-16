"""Exact metadata identities and immutable checkpoint reuse for ASR."""
import hashlib
import json

FIELDS=('source_id','substrate','case','injection_code','level','view','swapped')
CONTROLS={'identical','gain_plus0.5','gain_minus0.5','shift_plus1','shift_minus1','PCM16'}


def key(row):return tuple(row[name] for name in FIELDS)


def reference_key(row):
    role=row['substrate'] if row['case'] in CONTROLS else 'C'
    return row['source_id'],role,bool(row['swapped']),row['common_frames']


def load_resume(spec,out):
    resume=spec.get('resume')
    if resume is None:return [],{},[],{},{}
    for name,text in resume['files'].items():
        assert hashlib.sha256(text.encode()).hexdigest()==resume['file_hashes'][name]
    records=[json.loads(line) for line in resume['files']['records.jsonl'].splitlines()]
    assert len(records)==resume['expected_rows']==121
    mapping={key(row):row for row in records};assert len(mapping)==len(records)
    refs={};languages={}
    for row in records:
        assert row['source_id'] in spec['source_ids']
        assert row['reference']['text_sha256']==hashlib.sha256(row['reference']['text'].encode()).hexdigest()
        assert row['candidate']['text_sha256']==hashlib.sha256(row['candidate']['text'].encode()).hexdigest()
        assert row['substrate'] in ['C','Cv'] and row['view']=='whole'
        language=row['reference']['language'];assert language==row['candidate']['language']
        assert languages.setdefault(row['source_id'],language)==language
        rk=reference_key(row)
        if rk in refs:assert refs[rk]['token_ids']==row['reference']['token_ids']
        refs[rk]=row['reference']
    checkpoint=json.loads(resume['files']['checkpoint.json'])
    assert all(sum(r['source_id']==t['source_id'] for r in records)==50 for t in checkpoint['source_timing'])
    (out/'records.jsonl').write_text(resume['files']['records.jsonl'])
    (out/'resume.json').write_text(json.dumps({k:v for k,v in resume.items() if k!='files'},indent=2)+'\n')
    return records,mapping,checkpoint['source_timing'],refs,languages
