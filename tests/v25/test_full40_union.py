import ast, copy, hashlib, json, unittest
from pathlib import Path
from full40_checkpoint import digest, expected_keys, key, FROZEN_WORKER
from full40_union import union_full40, frozen_validation_block


class Full40UnionTests(unittest.TestCase):
    def setUp(self):
        self.spec=json.loads(Path('full40-union-fixture.json').read_text())
        self.resume=self.spec['resume']; self.origin=self.resume['origin']
        self.old=[json.loads(line) for line in self.resume['files']['records.jsonl'].splitlines()]
        completed=json.loads(self.resume['files']['checkpoint.json'])['completed_sources']
        ids=[sid for sid in self.origin['source_ids'] if sid not in completed]
        self.assignments=[dict(job='synthetic-continuation',source_ids=ids)]
        world={(r['source_id'],r['substrate']):r for r in map(json.loads,self.resume['files'].get('world.jsonl','').splitlines())}
        template=next(iter(world.values()))
        for sid in ids:
            for substrate in ['C','Cv']:
                world.setdefault((sid,substrate),dict(template,source_id=sid,substrate=substrate,available=True))
        records={key(r):copy.deepcopy(r) for r in self.old if r['source_id'] in ids}
        for sid in ids:
            for identity in expected_keys(sid,self.origin['code'],world):
                if identity in records:continue
                source,substrate,case,code,level,view,swapped=identity
                row=copy.deepcopy(self.old[0]);row.update(source_id=source,substrate=substrate,case=case,
                    injection_code=code,level=level,view=view,swapped=swapped,
                    common_frames=1320959 if case=='shift_minus1' else 1320960,wall_s=0)
                reverse=int(digest(('20261115:pair-v2:'+f'{sid}:{substrate}:{case}:{code}:{level}').encode()),16)%2
                row['candidate_slot']='B' if bool(reverse)!=swapped else 'A';records[identity]=row
        retained=''.join(line for line in self.resume['files']['records.jsonl'].splitlines(keepends=True)
            if json.loads(line)['source_id'] in ids)
        files={'records.jsonl':''.join(json.dumps(r)+'\n' for r in records.values()),
            'retained-records.jsonl':retained,
            'checkpoint.json':json.dumps(dict(code=self.origin['code'],completed_sources=ids,n_records=len(records))),
            'world.jsonl':''.join(json.dumps(row)+'\n' for (sid,_),row in world.items() if sid in ids)}
        self.parts=[dict(job='synthetic-continuation',source_ids=ids,contract_sha256=self.resume['contract_sha256'],
            frozen_worker_sha256=FROZEN_WORKER,origin_job=self.origin['job'],official_split='train',
            status='COMPLETE_EAR_PAIR_CONTINUATION_PART',files=files,file_hashes={n:digest(v.encode()) for n,v in files.items()},
            n_pairs=len(records),retained_pairs=len(retained.splitlines()),new_pairs=len(records)-len(retained.splitlines()))]

    def run_union(self):return union_full40(self.resume,self.parts,self.assignments)
    def rehash(self):self.parts[0]['file_hashes']={n:digest(v.encode()) for n,v in self.parts[0]['files'].items()}

    def test_full_union_preserves_every_original_record(self):
        rows,proof=self.run_union();lookup={key(r):r for r in rows}
        self.assertTrue(all(lookup[key(r)]==r for r in self.old));self.assertEqual(proof['n_sources'],40)
        self.assertTrue(proof['complete_identity_coverage']);self.assertEqual(proof['retained_pairs'],733)

    def test_changed_raw_bytes_rejected(self):
        self.parts[0]['files']['retained-records.jsonl']+='\n';self.rehash()
        with self.assertRaises(AssertionError):self.run_union()

    def test_changed_retained_score_rejected(self):
        rows=list(map(json.loads,self.parts[0]['files']['records.jsonl'].splitlines()))
        rows[0]['scores']['quality']=-100
        self.parts[0]['files']['records.jsonl']=''.join(json.dumps(r)+'\n' for r in rows);self.rehash()
        with self.assertRaises(AssertionError):self.run_union()

    def test_missing_measurement_rejected(self):
        part=self.parts[0];rows=part['files']['records.jsonl'].splitlines(keepends=True);rows.pop()
        part['files']['records.jsonl']=''.join(rows);part['n_pairs']-=1;part['new_pairs']-=1
        cp=json.loads(part['files']['checkpoint.json']);cp['n_records']-=1;part['files']['checkpoint.json']=json.dumps(cp);self.rehash()
        with self.assertRaises(AssertionError):self.run_union()

    def test_duplicate_shard_rejected(self):
        self.parts*=2;self.assignments*=2
        with self.assertRaises(AssertionError):self.run_union()

    def test_source_missing_from_assignment_rejected(self):
        self.assignments[0]['source_ids']=self.assignments[0]['source_ids'][:-1]
        with self.assertRaises(AssertionError):self.run_union()

    def test_changed_contract_or_worker_or_origin_rejected(self):
        for name in ['contract_sha256','frozen_worker_sha256','origin_job','official_split','status']:
            with self.subTest(name=name):
                old=self.parts[0][name];self.parts[0][name]='changed'
                with self.assertRaises(AssertionError):self.run_union()
                self.parts[0][name]=old

    def test_changed_world_evidence_rejected(self):
        rows=list(map(json.loads,self.parts[0]['files']['world.jsonl'].splitlines()));rows[0]['available']=not rows[0]['available']
        self.parts[0]['files']['world.jsonl']=''.join(json.dumps(r)+'\n' for r in rows);self.rehash()
        with self.assertRaises(AssertionError):self.run_union()

    def test_unverified_bytes_rejected(self):
        self.parts[0]['files']['records.jsonl']+=' '
        with self.assertRaises(AssertionError):self.run_union()

    def test_frozen_validation_uses_original_full40_block(self):
        source=Path('frozen-ear-worker.txt').read_text();block=frozen_validation_block(source)
        main=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='main')
        start=next(i for i,n in enumerate(main.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='ears' for t in n.targets))
        self.assertEqual(ast.dump(block),ast.dump(ast.Module(body=main.body[start:start+2],type_ignores=[])))
        with self.assertRaises(AssertionError):frozen_validation_block(source+'\n')
