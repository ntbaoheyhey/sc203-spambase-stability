"""W5 fixture acceptance; run on Kaggle, without dataset/model access."""
from copy import deepcopy
import hashlib
from pathlib import Path
import tempfile
import unittest
import numpy as np
import soundfile as sf
from w5_score_inputs import (ARMS, COMMON_FRAMES, EARS, HELPERS, sha, resolve,
                             read_wave, validate_entries, validate_calibrations)


def entries():
    rows = []
    for sid in ('100', '200'):
        for index in range(7):
            arms = {a: dict(path=sid+'/'+str(index)+'/'+a+'.wav', source_id=sid,
                    frames=1323000 if a in ('C','X') else COMMON_FRAMES,
                    sha256=hashlib.sha256((sid+a+(str(index) if a in ('X','V','S') else '')).encode()).hexdigest())
                    for a in ARMS}
            rows.append(dict(cohort='phase_r', item_id=sid+'_deg'+str(index), source_id=sid,
                official_split='train', domain='vocal', arms=arms, clean_sha256=arms['C']['sha256']))
    return rows


def calibration():
    hashes = {n:hashlib.sha256(n.encode()).hexdigest() for n in HELPERS}
    cal = dict(complete=True, provisional=False, threshold=.2, severity_boundaries=[.3,.5],
               fit_split='official_train_C_harmless_controls_only')
    value = dict(result=dict(status='COMPLETE_EAR_PAIR_VALIDATION', n_sources=40,
        pair_eligible=True, code='E3', cohort_kind='vocal', official_split='train',
        fresh_test_accessed=False, validation_sha256='a'*64), validation_sha256='a'*64,
        source_hashes=hashes, ears={ear:dict(phase='validation', accepted_codes=['E3'],
        calibration={'E3':deepcopy(cal)}) for ear in EARS})
    return {'vocal':value}, hashes


class W5Inputs(unittest.TestCase):
    def test_complete_seven_variant_source_blocks(self):
        self.assertEqual(dict(validate_entries(entries(), ['100','200'], ['300'])), {'100':7,'200':7})

    def test_missing_and_duplicate_variant(self):
        for rows in (entries()[:-1], entries()+entries()[:1]):
            with self.assertRaises(AssertionError): validate_entries(rows,['100','200'],[])

    def test_protected_and_wrong_source(self):
        with self.assertRaises(AssertionError): validate_entries(entries(),['100','200'],['100'])
        rows=entries(); rows[0]['arms']['S']['source_id']='300'
        with self.assertRaises(AssertionError): validate_entries(rows,['100','200'],[])

    def test_cross_cohort_or_domain_source(self):
        for key,value in [('cohort','fgd_dev'),('domain','no_vocal')]:
            rows=entries(); rows[0][key]=value
            with self.assertRaises(AssertionError): validate_entries(rows,['100','200'],[])

    def test_clean_alias_and_domain_binding(self):
        for mutate in ('clean_sha256','Cv'):
            rows=entries()
            if mutate=='Cv': rows[0]['arms']['Cv']['sha256']='b'*64
            else: rows[0][mutate]='b'*64
            with self.assertRaises(AssertionError): validate_entries(rows,['100','200'],[])

    def test_missing_arm_or_wrong_support(self):
        rows=entries(); rows[0]['arms'].pop('V')
        with self.assertRaises(AssertionError): validate_entries(rows,['100','200'],[])
        rows=entries(); rows[0]['arms']['S']['frames']=1323000
        with self.assertRaises(AssertionError): validate_entries(rows,['100','200'],[])

    def test_test_split_and_traversal_rejected(self):
        rows=entries(); rows[0]['official_split']='test'
        with self.assertRaises(AssertionError): validate_entries(rows,['100','200'],[])
        rows=entries(); rows[0]['arms']['C']['path']='../C.wav'
        with self.assertRaises(AssertionError): validate_entries(rows,['100','200'],[])

    def test_full_train_pair_accepted(self):
        domains,hashes=calibration(); validate_calibrations('E3',domains,hashes)

    def test_partial_single_family_or_wrong_domain_rejected(self):
        for key,value in [('n_sources',39),('pair_eligible',False),('cohort_kind','no_vocal'),('official_split','test')]:
            domains,hashes=calibration(); domains['vocal']['result'][key]=value
            with self.assertRaises(AssertionError): validate_calibrations('E3',domains,hashes)
        domains,hashes=calibration(); domains['vocal']['ears'][EARS[1]]['accepted_codes']=[]
        with self.assertRaises(AssertionError): validate_calibrations('E3',domains,hashes)

    def test_calibration_and_helper_drift_rejected(self):
        domains,hashes=calibration(); hashes=dict(hashes); hashes['ear_transport.py']='b'*64
        with self.assertRaises(AssertionError): validate_calibrations('E3',domains,hashes)
        for key,value in [('provisional',True),('fit_split','test')]:
            domains,hashes=calibration(); domains['vocal']['ears'][EARS[0]]['calibration']['E3'][key]=value
            with self.assertRaises(AssertionError): validate_calibrations('E3',domains,hashes)

    def test_unimplemented_domains_and_codes_rejected(self):
        domains,hashes=calibration()
        for code in ('E1','E2','E2m','E7'):
            with self.assertRaises(AssertionError): validate_calibrations(code,domains,hashes)
        with self.assertRaises(AssertionError): validate_calibrations('E3',{},hashes)

    def test_hash_missing_ambiguous_and_traversal(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp); (root/'a').mkdir(); p=root/'a/C.wav'; p.write_bytes(b'fixture')
            pin=dict(path='C.wav',sha256=sha(p)); self.assertEqual(resolve(pin,root),p)
            for bad in [dict(pin,sha256='0'*64),dict(pin,path='../C.wav')]:
                with self.assertRaises(AssertionError): resolve(bad,root)
            (root/'b').mkdir(); (root/'b/C.wav').write_bytes(p.read_bytes())
            with self.assertRaises(AssertionError): resolve(pin,root)

    def test_waveform_support_header_and_finite(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'C.wav'; wave=np.zeros((1323000,2),dtype=np.float32)
            def pin(): return dict(path='C.wav',sha256=sha(path),frames=len(wave))
            sf.write(path,wave,44100,subtype='FLOAT')
            self.assertEqual(read_wave(pin(),temp).shape,(COMMON_FRAMES,2))
            sf.write(path,wave,48000,subtype='FLOAT')
            with self.assertRaises(AssertionError): read_wave(pin(),temp)
            wave[0,0]=np.nan; sf.write(path,wave,44100,subtype='FLOAT')
            with self.assertRaises(AssertionError): read_wave(pin(),temp)


if __name__=='__main__': unittest.main()
