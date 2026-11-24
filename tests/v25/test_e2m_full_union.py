"""Fail closed on provenance, overlap, retention and structural coverage."""
import copy
import hashlib
import json
import unittest
from e2m_full_union import combine, required_keys, FIELDS


def setup():
    ids=[str(i) for i in range(40)]
    plan=dict(source_ids=ids,pilot_source_ids=ids[:4],pilot_records=280,
        contract_sha256='contract',shards=[dict(job='part'+str(i),source_ids=ids[4+i*6:10+i*6]) for i in range(6)])
    groups=[('pilot',ids[:4])]+[(s['job'],s['source_ids']) for s in plan['shards']]
    parts=[]
    for name,sources in groups:
        rows=[]
        for sid in sources:
            keys=required_keys(sid)|{(sid,s,'injected','E2m',level,'whole',swap)
                for s in ['C','Cv'] for level in range(3) for swap in [False,True]}
            for k in sorted(keys,key=str):
                row=dict(zip(FIELDS,k))
                row.update(candidate_slot='A',common_frames=1320959 if row['case']=='shift_minus1' else 1320960,
                    scores=dict(dsp=1.,quality=1.))
                rows.append(row)
        body=''.join(json.dumps(r)+'\n' for r in rows)
        parts.append(dict(part=name,source_ids=sources,contract_sha256='contract',official_split='train',
            records_text=body,records_sha256=hashlib.sha256(body.encode()).hexdigest()))
    plan['pilot_records_sha256']=parts[0]['records_sha256']
    return plan,parts


def replace_rows(part,rows):
    part['records_text']=''.join(json.dumps(r)+'\n' for r in rows)
    part['records_sha256']=hashlib.sha256(part['records_text'].encode()).hexdigest()


class FullUnion(unittest.TestCase):
    def test_full_retention_and_order(self):
        p,parts=setup()
        rows=combine(p,list(reversed(parts)))
        self.assertEqual(len(rows),2800)
        self.assertEqual([r for r in rows if r['source_id'] in p['pilot_source_ids']],
            [json.loads(line) for line in parts[0]['records_text'].splitlines()])

    def test_missing_source_part_rejected(self):
        p,parts=setup()
        with self.assertRaises(AssertionError):combine(p,parts[:-1])

    def test_duplicate_source_or_key_rejected(self):
        p,parts=setup();parts[-1]['source_ids'][0]=parts[-2]['source_ids'][0]
        with self.assertRaises(AssertionError):combine(p,parts)
        p,parts=setup()
        rows=[json.loads(line) for line in parts[-1]['records_text'].splitlines()]
        replace_rows(parts[-1],rows+[rows[0]])
        with self.assertRaises(AssertionError):combine(p,parts)

    def test_changed_pilot_and_hash_rejected(self):
        p,parts=setup()
        rows=[json.loads(line) for line in parts[0]['records_text'].splitlines()]
        rows[0]['scores']['dsp']=99.
        replace_rows(parts[0],rows)
        with self.assertRaises(AssertionError):combine(p,parts)
        p,parts=setup();parts[-1]['records_sha256']='changed'
        with self.assertRaises(AssertionError):combine(p,parts)

    def test_contract_and_test_split_rejected(self):
        p,parts=setup();parts[-1]['contract_sha256']='changed'
        with self.assertRaises(AssertionError):combine(p,parts)
        p,parts=setup();parts[-1]['official_split']='test'
        with self.assertRaises(AssertionError):combine(p,parts)

    def test_missing_injection_preserved_but_controls_required(self):
        p,parts=setup()
        rows=[json.loads(line) for line in parts[-1]['records_text'].splitlines()]
        sid=parts[-1]['source_ids'][0]
        kept=[r for r in rows if not(r['source_id']==sid and r['case']=='injected')]
        replace_rows(parts[-1],kept)
        self.assertEqual(len(combine(p,parts)),2788)
        replace_rows(parts[-1],kept[1:])
        with self.assertRaises(AssertionError):combine(p,parts)

    def test_support_rejected(self):
        p,parts=setup()
        rows=[json.loads(line) for line in parts[-1]['records_text'].splitlines()]
        rows[0]['common_frames']=1
        replace_rows(parts[-1],rows)
        with self.assertRaises(AssertionError):combine(p,parts)


if __name__=='__main__':
    unittest.main()
