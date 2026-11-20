"""Remote-only metadata tests for the separate public-validation admission."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path.cwd()/'scripts/lanes/c4'))
from public_baseline_guard import (PUBLIC_BASELINE_AUTHORITY, SISNR_BOUND_SOURCES,
    validate_public_baseline, validate_public_baseline_mounts)
from guards import PUBLIC_INTAKE_AUTHORITY, science_allowed


def fixture(root, *, count=250, condition='DT0', split='validation',
            intake_status='COMPLETE_C4_PUBLIC_INTAKE', controls_pass=True):
    manifest = dict(authority=copy.deepcopy(PUBLIC_BASELINE_AUTHORITY), new_test_compute=False, inputs=[])
    def put(path, value, pin=True):
        p = root/path; p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(value) if not isinstance(value,str) else value)
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        if pin: manifest['inputs'].append(dict(ref=path,sha256=digest))
        return digest
    hashes = {name:put(name,'fixed synthetic source '+name,False) for name in SISNR_BOUND_SOURCES}
    put('docs/lanes/c4/PUBLIC_BSR_PROTOCOL.md','Prospective protocol fixture')
    cohort_path = 'outputs/lanes/c4/jobs/c4-fixture/collected/intake/cohort.json'
    ids = [f'{i:03d}' for i in range(count)]
    cohort = dict(source_ids=ids, records=[dict(source_id=s,official_split=split,condition=condition) for s in ids],
                  selection_before_outcomes=True, official_split=split,
                  archive_sha256=PUBLIC_INTAKE_AUTHORITY['archive_sha256'])
    cohort_sha = put(cohort_path,cohort)
    intake = dict(status=intake_status,all_pass=True,source_hashes={},authority=PUBLIC_INTAKE_AUTHORITY,
                  source_count=250,target_count=250,mixture_count=3250,selected_members=500,
                  archive=dict(sha256=PUBLIC_INTAKE_AUTHORITY['archive_sha256'],
                               bytes=PUBLIC_INTAKE_AUTHORITY['archive_bytes']),
                  selection_before_outcomes=True,waveform_decode_calls=0,model_calls=0,metric_calls=0,
                  training_steps=0,cohort_sha256=cohort_sha,c2_dependent=False,scientific_admission=False)
    result_path = str(Path(cohort_path).with_name('result.json'))
    result_sha = put(result_path,intake)
    public_ref = 'baseline/sc203-c4-fixture-intake'
    proof = dict(all_pass=True,private_verified=True,phase='public-reproduction-intake',version=1,
                 kernel_ref=public_ref,result_path=result_path,result_sha256=result_sha,source_hashes={})
    proof_path = 'outputs/lanes/c4/provenance/intake_verified.json'
    manifest['intake_proof'] = dict(path=proof_path,sha256=put(proof_path,proof))
    manifest['intake'] = dict(kernel_ref=public_ref,version=1,result_sha256=result_sha,cohort_sha256=cohort_sha)
    tested = dict(status='COMPLETE_C4_SISNR_TESTS',all_pass=True,source_hashes=hashes,tests=6,
                  controls={str(i):controls_pass for i in range(6)}, public_waveform_reads=0,model_calls=0)
    test_path = 'outputs/lanes/c4/jobs/c4-fixture-tests/collected/tests/result.json'
    test_sha = put(test_path,tested)
    proof = dict(all_pass=True,private_verified=True,phase='guard-test',version=1,
                 kernel_ref='baseline/sc203-c4-fixture-tests',result_path=test_path,result_sha256=test_sha,
                 source_hashes=hashes)
    proof_path = 'outputs/lanes/c4/provenance/sisnr_verified.json'
    manifest['sisnr_proof'] = dict(path=proof_path,sha256=put(proof_path,proof))
    return manifest


class PublicBaselineTests(unittest.TestCase):
    def test_current_guard_proof_covers_baseline_helper_and_tests(self):
        from guards import validate_public_intake_proof
        names = ['scripts/lanes/c4/guards.py','tests/lanes/c4/test_guards.py',
                 'scripts/lanes/c4/public_baseline_guard.py','tests/lanes/c4/test_public_baseline_guard.py',
                 'scripts/lanes/c4/guard_worker.py']
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); hashes = {}
            for name in names:
                path = root/name; path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text('fixed source '+name)
                hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
            path = Path('outputs/lanes/c4/provenance/guards_verified.json')
            (root/path).parent.mkdir(parents=True)
            proof = dict(all_pass=True,private_verified=True,phase='guard-test',source_hashes=hashes)
            (root/path).write_text(json.dumps(proof))
            digest = hashlib.sha256((root/path).read_bytes()).hexdigest()
            row = dict(authority=PUBLIC_BASELINE_AUTHORITY,guard_proof=dict(path=str(path),sha256=digest),
                       inputs=[dict(ref=str(path),sha256=digest)])
            validate_public_intake_proof(root,row)
            for name in names[2:]:
                original = (root/name).read_text()
                (root/name).write_text('untested source')
                with self.subTest(name=name),self.assertRaises(RuntimeError): validate_public_intake_proof(root,row)
                (root/name).write_text(original)

    def test_only_exact_fixed_public_baseline_authority(self):
        row = dict(authority=copy.deepcopy(PUBLIC_BASELINE_AUTHORITY),new_test_compute=False)
        self.assertTrue(science_allowed(row))
        for name,value in PUBLIC_BASELINE_AUTHORITY.items():
            bad = copy.deepcopy(row)
            bad['authority'][name] = not value if isinstance(value,bool) else value+1 if isinstance(value,int) else value+'-changed'
            with self.subTest(field=name), self.assertRaises(RuntimeError): science_allowed(bad)
        for field,value in [('c2_cohort_sha256','a'*64),('confirm_once_receipt','present')]:
            bad = copy.deepcopy(row); bad['authority'][field] = value
            with self.assertRaises(RuntimeError): science_allowed(bad)
        row['new_test_compute'] = True
        with self.assertRaises(RuntimeError): science_allowed(row)

    def test_verified_full_cohort_and_sisnr_are_required(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); manifest = fixture(root)
            self.assertTrue(validate_public_baseline(root,manifest))
            for field in ['intake_proof','sisnr_proof','intake']:
                bad = copy.deepcopy(manifest); del bad[field]
                with self.subTest(field=field), self.assertRaises(RuntimeError): validate_public_baseline(root,bad)

    def test_layout_receipt_cannot_admit_inference(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); manifest = fixture(root,intake_status='COMPLETE_C4_PUBLIC_LAYOUT')
            with self.assertRaises(RuntimeError): validate_public_baseline(root,manifest)

    def test_subset_other_condition_and_other_split_denied(self):
        for options in [dict(count=249),dict(count=251),dict(condition='DT1'),dict(split='train'),dict(split='test')]:
            with self.subTest(options=options), tempfile.TemporaryDirectory() as temp:
                root = Path(temp); manifest = fixture(root,**options)
                with self.assertRaises(RuntimeError): validate_public_baseline(root,manifest)

    def test_missing_pins_failed_controls_and_stale_sources_denied(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); manifest = fixture(root,controls_pass=False)
            with self.assertRaises(RuntimeError): validate_public_baseline(root,manifest)
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); manifest = fixture(root)
            bad = copy.deepcopy(manifest); bad['inputs'] = []
            with self.assertRaises(RuntimeError): validate_public_baseline(root,bad)
            (root/SISNR_BOUND_SOURCES[0]).write_text('untested changed source')
            with self.assertRaises(RuntimeError): validate_public_baseline(root,manifest)

    def test_no_c2_or_other_dataset_mounts(self):
        manifest = dict(intake=dict(kernel_ref='baseline/sc203-c4-fixture-intake'))
        metadata = dict(is_private=True,enable_gpu=True,enable_internet=True,
                        kernel_sources=[manifest['intake']['kernel_ref']],
                        dataset_sources=['lquangnhtt/sc203-v21-pinned-metric-wheels-20261110'])
        validate_public_baseline_mounts(metadata,manifest)
        for key,value in [('kernel_sources',metadata['kernel_sources']+['method/sc203-c2-cohort']),
                          ('dataset_sources',metadata['dataset_sources']+['other/test']),
                          ('is_private',False),('enable_gpu',False)]:
            bad = copy.deepcopy(metadata); bad[key] = value
            with self.subTest(key=key),self.assertRaises(RuntimeError): validate_public_baseline_mounts(bad,manifest)


if __name__ == '__main__':
    unittest.main()
