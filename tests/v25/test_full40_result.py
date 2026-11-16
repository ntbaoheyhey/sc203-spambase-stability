import copy,json,tempfile,unittest
from pathlib import Path
from full40_result import validate_link,verified_json,resolve_full40_result,sha


class Full40ResultTests(unittest.TestCase):
    def setUp(self):
        fixture=json.loads(Path('full40-result-fixture.json').read_text())
        self.origin=fixture['origin'];self.plan=fixture['plan'];self.job=self.plan['origin']
        self.target='ear-pair-'+self.origin['code'].lower()+'-full40-aggregate-r1'
        shared=dict(contract_sha256=self.plan['contract_sha256'],frozen_worker_sha256=self.origin['source_hashes']['ear_pair_worker.py'])
        self.aggregate=dict(shared,status='COMPLETE',phase='full40_aggregate',resume_origin=self.job,code=self.origin['code'])
        self.coverage=dict(shared,original_status=self.origin['status'],resume_origin=self.job,complete_identity_coverage=True,
            n_sources=40,n_pairs=2960,new_pairs=2227,retained_pairs=733,source_ids=self.origin['source_ids'],
            part_jobs=[p['job'] for p in self.plan['shards']],raw_origin_sha256=self.plan['raw_sha256'])
        self.result=dict(self.coverage,status='COMPLETE_EAR_PAIR_FULL40_AGGREGATE',code=self.origin['code'],
            official_split='train',fresh_test_accessed=False,adopted_for_W2=False)
        self.validation={name:dict(phase='validation') for name in ['primary_DSP','ViSQOL_shared_headroom']}

    def validate(self):return validate_link(self.job,self.origin,self.plan,self.target,self.aggregate,self.result,self.coverage,self.validation)

    def test_valid_link_keeps_terminal_origin(self):
        original=copy.deepcopy(self.origin);self.validate();self.assertEqual(self.origin,original)

    def test_partial_or_pilot_result_rejected(self):
        for field,value in [('status','COMPLETE_EAR_PAIR_CONTINUATION_PART'),('n_sources',39),('official_split','test'),('adopted_for_W2',True)]:
            with self.subTest(field=field):
                old=self.result[field];self.result[field]=value
                with self.assertRaises(AssertionError):self.validate()
                self.result[field]=old

    def test_wrong_domain_or_family_contract_rejected(self):
        for field in ['code','resume_origin','contract_sha256','frozen_worker_sha256']:
            with self.subTest(field=field):
                old=self.aggregate[field];self.aggregate[field]='changed'
                with self.assertRaises(AssertionError):self.validate()
                self.aggregate[field]=old

    def test_incomplete_or_duplicate_assignment_rejected(self):
        original=copy.deepcopy(self.plan)
        for ids in [self.plan['shards'][0]['source_ids'][:-1],self.plan['shards'][0]['source_ids']*2]:
            self.plan=copy.deepcopy(original);self.plan['shards'][0]['source_ids']=ids
            with self.assertRaises(AssertionError):self.validate()

    def test_changed_retained_hash_or_counts_rejected(self):
        self.coverage['raw_origin_sha256']=dict(self.coverage['raw_origin_sha256'],new='changed')
        with self.assertRaises(AssertionError):self.validate()

    def test_provisional_validation_rejected(self):
        self.validation['primary_DSP']['phase']='continuation_shard'
        with self.assertRaises(AssertionError):self.validate()

    def test_completed_origin_cannot_be_replaced(self):
        self.origin['status']='COMPLETE'
        with self.assertRaises(AssertionError):self.validate()

    def test_unfinished_aggregate_returns_original(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);folder=root/'outputs/v25/jobs'/self.job;folder.mkdir(parents=True)
            (folder/'manifest.json').write_text(json.dumps(self.origin))
            p=root/'outputs/v25/provenance'/(self.job+'-continuation-plan.json');p.parent.mkdir();p.write_text(json.dumps(self.plan))
            self.assertEqual(resolve_full40_result(self.job,root),self.job)
            other=root/'outputs/v25/jobs'/self.target;other.mkdir();(other/'manifest.json').write_text(json.dumps(dict(status='RUNNING')))
            self.assertEqual(resolve_full40_result(self.job,root),self.job)

    def test_verified_output_rejects_mutated_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp);path=folder/'collected/ear-pair/result.json';path.parent.mkdir(parents=True)
            path.write_text(json.dumps(self.result));m=dict(status='COMPLETE',end_utc='2026-11-16T00:00:00+00:00',
                outputs=[dict(path=str(path),bytes=path.stat().st_size,sha256=sha(path))]);(folder/'manifest.json').write_text(json.dumps(m))
            self.assertEqual(verified_json(folder,'ear-pair/result.json')[0],self.result)
            path.write_text(path.read_text()+' ')
            with self.assertRaises(AssertionError):verified_json(folder,'ear-pair/result.json')
