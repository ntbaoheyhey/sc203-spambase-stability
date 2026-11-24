"""Strict provenance and source union; no numerical change to the frozen ears."""
import hashlib
import json

FIELDS=('source_id','substrate','case','injection_code','level','view','swapped')
CONTROLS=('gain_plus0.5','gain_minus0.5','shift_plus1','shift_minus1','PCM16')


def key(row):
    return tuple(row[k] for k in FIELDS)


def required_keys(sid):
    keys=set()
    for substrate in ['C','Cv']:
        cases=[('identical',None,None),*[(c,None,None) for c in CONTROLS]]
        if substrate=='Cv':
            cases.append(('baseline',None,None))
        cases.extend(('cross_artifact','E'+str(i),1) for i in range(2,10))
        for case,code,level in cases:
            for swapped in [False,True]:
                keys.add((sid,substrate,case,code,level,'whole',swapped))
    return keys


def combine(plan, parts):
    """Never average shard thresholds/AUC; return original records for full fit."""
    expected=set(plan['source_ids'])
    assert len(expected)==len(plan['source_ids'])==40
    expected_parts={'pilot':set(plan['pilot_source_ids'])}
    expected_parts.update({s['job']:set(s['source_ids']) for s in plan['shards']})
    assert len(parts)==len(expected_parts)
    assert {p['part'] for p in parts}==set(expected_parts)
    seen_sources=set();seen_keys=set();all_rows=[]
    for part in parts:
        ids=set(part['source_ids'])
        assert len(ids)==len(part['source_ids']) and ids==expected_parts[part['part']]
        assert not seen_sources.intersection(ids)
        seen_sources.update(ids)
        assert part['contract_sha256']==plan['contract_sha256']
        assert part['official_split']=='train'
        body=part['records_text']
        digest=hashlib.sha256(body.encode()).hexdigest()
        assert digest==part['records_sha256']
        if part['part']=='pilot':
            assert digest==plan['pilot_records_sha256']
        rows=[json.loads(line) for line in body.splitlines()]
        assert rows and {r['source_id'] for r in rows}==ids
        if part['part']=='pilot':
            assert len(rows)==plan['pilot_records']==280
        keys={key(r) for r in rows}
        assert len(keys)==len(rows) and not seen_keys.intersection(keys)
        seen_keys.update(keys)
        for sid in ids:
            mandatory=required_keys(sid)
            assert mandatory<=keys
            injected={(sid,s,'injected','E2m',level,'whole',swapped)
                for s in ['C','Cv'] for level in range(3) for swapped in [False,True]}
            actual={k for k in keys if k[0]==sid}
            assert actual<=mandatory|injected
            # No eligible target means zero injection records, never replacement.
            assert len(actual & injected) in [0,12]
        for row in rows:
            assert type(row['swapped']) is bool
            assert row['candidate_slot'] in ['A','B']
            expected_frames=1320959 if row['case']=='shift_minus1' else 1320960
            assert row['common_frames']==expected_frames
            assert set(row['scores'])=={'dsp','quality'}
        all_rows.extend(rows)
    assert seen_sources==expected
    return all_rows
