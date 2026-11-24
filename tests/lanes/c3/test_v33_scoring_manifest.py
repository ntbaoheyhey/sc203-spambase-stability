"""Reject leaked cohorts, substituted identities and ambiguous arm manifests."""
import copy
import json
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from src.lanes.c3.eval.manifest_v33 import validate_request,validate_audio_geometry


class ScoringRequestTests(unittest.TestCase):
    def setUp(self):
        self.item=json.loads(Path('outputs/lanes/c3/splits_v33/DEV_FIT_rows.jsonl').read_text().splitlines()[0])
        self.membership={self.item['row_id']:self.item}
        pin=dict(path='render/item.wav',sha256='a'*64)
        self.spec=dict(split='DEV_FIT',profile='fast',candidate_arms=['E2_ORACLE'],
            items=[dict(self.item,reference_record=dict(path='stage/record.json',sha256='b'*64),
                        arms={k:dict(pin) for k in ('C','X','E2_ORACLE')})])

    def test_arbitrary_name_and_duplicate_rejection(self):
        validate_request(self.spec,self.membership)
        self.spec['items']*=2
        with self.assertRaises(AssertionError):validate_request(self.spec,self.membership)

    def test_identity_and_cohort_isolation(self):
        for key,value in [('split','DEV_GATE'),('source_id','substituted'),('prompt','different')]:
            spec=copy.deepcopy(self.spec);spec['items'][0][key]=value
            with self.subTest(key=key),self.assertRaises(AssertionError):validate_request(spec,self.membership)
        self.spec['split']='CONFIRM'
        with self.assertRaises(AssertionError):validate_request(self.spec,self.membership)

    def test_path_hash_and_arm_completeness(self):
        for field,value in [('path','../other.wav'),('path','/absolute.wav'),('sha256','unbound')]:
            spec=copy.deepcopy(self.spec);spec['items'][0]['arms']['E2_ORACLE'][field]=value
            with self.subTest(field=field,value=value),self.assertRaises(AssertionError):validate_request(spec,self.membership)
        del self.spec['items'][0]['arms']['X']
        with self.assertRaises(AssertionError):validate_request(self.spec,self.membership)

    def test_prefix_candidate_requires_explicit_support(self):
        pin=dict(frames=1320960,scoring_support=[0,1320960])
        validate_audio_geometry('M1',pin,frames=1320960,channels=2,sample_rate=44100)
        for arm in ['C','X','S']:
            with self.subTest(arm=arm),self.assertRaises(AssertionError):
                validate_audio_geometry(arm,pin,frames=1320960,channels=2,sample_rate=44100)
        with self.assertRaises(AssertionError):
            validate_audio_geometry('M1',{},frames=1320960,channels=2,sample_rate=44100)
        with self.assertRaises(AssertionError):
            validate_audio_geometry('M1',pin,frames=1320959,channels=2,sample_rate=44100)


if __name__=='__main__':unittest.main()
