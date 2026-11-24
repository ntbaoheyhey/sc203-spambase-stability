"""Check the VAL clean reference, direct distances, separator floors and compatible resume."""
from copy import deepcopy
from contextlib import ExitStack
import csv
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'src/lanes/c3'),str(ROOT/'scripts/lanes/c3')]
from run_sonic_eval_v35 import EVALUATION_SHA
from run_sonic_selector_v35 import DESIGN, PIPELINE_SHA, REV
from run_sonic_val_localise_v35 import paired_inputs
import kaggle_v34
import run_sonic_val_localise_v35 as launcher
from sonic_val_localise_v35 import direct_distances, restore, separator_floors, slot_identity


class VocalReferences(unittest.TestCase):
    def setUp(self):
        sid = 'TEST'
        self.roster = [dict(row_id='TEST_deg1',source_id=sid,prompt='prompt',types=['dark'],vocal_label='vocal')]
        native = 'owner/sc203-c3-v34-val-eval-stage-e001-r1'
        producer = 'owner/sc203-c3-v34-val-eval-pr5-e001-r1'
        x = dict(ref=native,path='native/X.flac',version=1,sha256='1'*64)
        c = dict(x,path='native/C.flac',sha256='2'*64)
        self.stage = dict(ref=native,rows=[dict(self.roster[0],status='READY',reason='',x=x,c=c)])
        base = dict(ref=producer,stage_ref=native,version=1,design_commit=DESIGN,roster_sha256=EVALUATION_SHA,
                    pipeline_sha256=PIPELINE_SHA,role='held_out_for_design',scoring_support=[0,1320960],
                    native_frames=1323000,n_ready=1,n_requested=1,recipe='pr5')
        prefix = 'val_eval_pr5/items/TEST_deg1/'
        self.pr5 = dict(base,stage_sha256='stage',dataset_revision=REV,
                        rows=[dict(self.roster[0],status='READY',reason='',x=dict(x,ref=producer,path=prefix+'X.flac'),
                                   s=dict(x,ref=producer,path=prefix+'S.wav',sha256='3'*64))])
        self.codec = dict(base,rows=[dict(status='READY',reason='',source_ids=[sid],c=c,
                         cv=dict(c,ref=producer,path='val_eval_pr5/clean/'+c['sha256']+'/Cv_FLOAT.wav',sha256='4'*64))])

    def pairs(self):
        return paired_inputs(self.roster,self.stage,self.pr5,self.codec,'stage')

    def test_pairing_needs_the_same_clean_codec_and_republished_X(self):
        item = self.pairs()['TEST_deg1']
        self.assertEqual(item['c'],self.stage['rows'][0]['c'])
        self.assertEqual(item['cv'],self.codec['rows'][0]['cv'])
        self.pr5['rows'][0]['x']['sha256']='9'*64
        with self.assertRaisesRegex(ValueError,'references'):
            self.pairs()
        self.pr5['rows'][0]['x']['sha256']='1'*64
        self.codec['rows'][0].update(status='PENDING',reason='CV_NOT_READY',cv=None)
        self.codec['n_ready']=0
        self.assertEqual(self.pairs()['TEST_deg1']['reason'],'CV_NOT_READY')

    def test_direct_B_and_floor_require_the_original_comparisons(self):
        d=lambda a,b:abs(a-b)
        measured=direct_distances(1.,2.,4.,.5,d)
        self.assertEqual(measured,dict(d_X_C=3.,d_C_C=0.,d_Cv_C=1.,d_S_C=.5,d_S_Cv=1.5))
        clean=dict(a=1.,b=3.,c=4.)
        levels=dict(a=.1,b=.2,c=5.)
        self.assertEqual(separator_floors(clean,levels,d),dict(a=3.,b=2.,c=5.))
        del clean['b']
        self.assertEqual(separator_floors(clean,levels,d),dict(a=None,b=None,c=None))

    def test_resume_keeps_distinct_separators_and_raw_input_identity(self):
        items=self.pairs()
        saved=dict(slot_identity(items['TEST_deg1'],'a','recipe'),status='READY',d_S_Cv=.2)
        records={}
        restore(records,[saved,saved],items,('a','b'),'recipe')
        self.assertEqual(len(records),1)
        with self.assertRaisesRegex(ValueError,'Conflicting'):
            restore(records,[dict(saved,d_S_Cv=.8)],items,('a','b'),'recipe')
        changed=deepcopy(items)
        changed['TEST_deg1']['s']['sha256']='6'*64
        with self.assertRaisesRegex(ValueError,'Incompatible'):
            restore({},[saved],changed,('a','b'),'recipe')


class LocalisationCollection(unittest.TestCase):
    def setUp(self):
        contexts = ExitStack()
        self.addCleanup(contexts.close)
        self.out = Path(contexts.enter_context(TemporaryDirectory())) / 'sonic_eval_v35'
        self.ledger = self.out.parent / 'RUNS.csv'
        with (ROOT/'outputs/lanes/c3/RUNS.csv').open() as original:
            self.ledger.write_text(original.readline())
        self.owner, self.name = 'vanthinhh', 'sc203-c3-v34-val-loc-synthetic-r1'
        self.ref = self.owner + '/' + self.name
        self.api = Mock()
        self.files = [SimpleNamespace(file_name='val_localisation/records.jsonl', url='private-records')]
        contexts.enter_context(patch.object(launcher, 'OUT', self.out))
        contexts.enter_context(patch.object(kaggle_v34, 'guard'))
        contexts.enter_context(patch.object(kaggle_v34, 'authenticate', return_value=self.api))
        contexts.enter_context(patch.object(kaggle_v34, 'output_pages', return_value=[SimpleNamespace(files=self.files)]))
        self.fetch = contexts.enter_context(patch('requests.get'))

    def rows(self):
        with self.ledger.open(newline='') as stream:
            return list(csv.DictReader(stream))

    def collect(self, state):
        self.api.kernels_status.return_value.status.name = state
        launcher.collect_localisation(self.owner, self.name)

    def test_zero_output_and_active_run_never_use_old_local_status(self):
        folder = self.out / self.name
        folder.mkdir(parents=True)
        (folder/'status.json').write_text('stale local file')
        self.collect('QUEUED')
        self.assertEqual(self.rows(), [])
        self.collect('CANCELLED')
        self.collect('CANCELLED')
        self.fetch.assert_not_called()
        record, = self.rows()
        self.assertEqual((record['kaggle_ref'],record['n_sources']), (self.ref,''))
        self.assertIn('CANCELLED', record['key_result'])
        self.assertIn('UNKNOWN', record['gpu_hours'])
        with self.assertRaisesRegex(RuntimeError, 'Missing output tables'):
            self.collect('COMPLETE')

    def test_partial_and_complete_checkpoint_use_only_technical_status(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        self.files.append(SimpleNamespace(file_name='val_localisation/status.json', url='technical'))
        status = dict(ref=self.ref, version=1, role=launcher.ROLE, roster_sha256=EVALUATION_SHA,
                      scoring_support=launcher.SUPPORT, reference='z(C)', n_tracks=2, n_variants=3,
                      requested=9, n_retained=4, n_ready=3, n_undefined=1, n_partial=0, n_reused=1,
                      n_missing_inputs=0, n_errors=2, status='PARTIAL', recipe='synthetic', gpu_hours=.125)
        self.fetch.return_value.content = json.dumps(status).encode()
        replace = Path.replace
        published = Barrier(2)
        def publish(path, target):
            published.wait(timeout=5)
            return replace(path, target)
        with patch.object(Path, 'replace', publish), ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(self.collect, ['ERROR','ERROR']))
        partial, = self.rows()
        self.assertEqual((partial['n_sources'], partial['gpu_hours']), ('','0.125'))
        self.assertIn('4/9', partial['key_result'])
        self.assertIn('3 ô còn lại', partial['key_result'])
        self.name += '-retry'
        with self.assertRaisesRegex(ValueError, 'another run'):
            self.collect('COMPLETE')
        status.update(ref=self.owner+'/'+self.name, status='COMPLETE', n_retained=9, n_ready=8, n_errors=0)
        self.fetch.return_value.content = json.dumps(status).encode()
        self.collect('COMPLETE')
        self.assertEqual(len(self.rows()), 2)
        self.assertEqual(self.rows()[1]['n_sources'], '2')
        self.assertTrue(all(call.args == ('technical',) for call in self.fetch.call_args_list))


class PrivateTables(unittest.TestCase):
    def test_private_original_records_keep_missing_reason_and_clean_floor(self):
        from run_sonic_val_analysis_v35 import ANALYSIS_SHA, CREDITS_SHA, registered_credits
        from run_sonic_eval_v35 import SHARDS,stage_spec
        from sonic_val_private_tables_v35 import analyse
        from sonic_val_tables_v35 import MODELS
        ref='worker/sc203-c3-v34-val-loc-synthetic-r1'
        rows=[r for r in stage_spec(SHARDS)['rows'] if r['source_id'] in ('2041004','2056818','47393','1460025')]
        spec=dict(ref='worker/result',streams=[dict(kind='localisation',ref=ref,path='val_localisation/records.jsonl')],
                  roster=rows,credits=registered_credits(),roster_sha256=EVALUATION_SHA,credit_sha256=CREDITS_SHA,
                  analysis_manifest_sha256=ANALYSIS_SHA,analysis_row_ids=[r['row_id'] for r in rows],
                  native_x=[],analyses=['localisation','floor'],draws=31,seed=20261120)
        skipped=rows[0]['row_id']
        identified = next(r['row_id'] for r in rows[1:] if r['vocal_label']=='vocal')
        with TemporaryDirectory() as tmp:
            root=Path(tmp)/'input'
            folder=root/ref/'val_localisation'
            folder.mkdir(parents=True)
            status=dict(ref=ref,role='held_out_for_design',roster_sha256=EVALUATION_SHA,reference='z(C)',
                        scoring_support=[0,1320960],missing_rows={skipped:'MISSING_CV'},errors={})
            (folder/'status.json').write_text(json.dumps(status))
            with (folder/'records.jsonl').open('w') as f:
                for row in rows[1:]:
                    hashes = dict(zip(('x','c','cv','s'), (c*64 for c in 'abcd'))) if row['row_id']==identified else {}
                    for m in MODELS:
                        f.write(json.dumps(dict(row_id=row['row_id'],source_id=row['source_id'],
                                               separator=m,reference='z(C)',floor=.25,d_X_C=.3,d_C_C=0.,
                                               d_Cv_C=.2,d_S_C=.5,d_S_Cv=.4,input_sha256=hashes))+'\n')
            out=Path(tmp)/'out'
            analyse(spec,root,out)
            with (out/'floors.csv').open() as f:
                floors=[r for r in csv.DictReader(f) if r['panel']=='vocal']
            self.assertEqual(len(floors),9)
            self.assertTrue(all(abs(float(r['estimate'])-.25)<1e-12 for r in floors))
            with (out/'membership.csv').open() as f:
                members=[r for r in csv.DictReader(f) if r['row_id']==skipped]
            self.assertTrue(members and all(r['reason']=='MISSING_CV' for r in members))
            self.assertEqual(json.loads((out/'status.json').read_bytes())['status'],'COMPLETE')
            shared = Path(tmp)/'shared'
            analyse(dict(spec,common_quartet=True),root,shared)
            self.assertEqual((shared/'floors.csv').read_bytes(),(out/'floors.csv').read_bytes())
            self.assertTrue(json.loads((shared/'status.json').read_bytes())['common_quartet'])
            with (shared/'common_localisation.csv').open() as stream:
                joint = [r for r in csv.DictReader(stream) if r['panel']=='vocal' and r['weighting']=='equal_track_all'
                         and r['endpoint']=='A_minus_B']
            self.assertEqual(len(joint),3)
            self.assertTrue(all(r['n_variants']=='1' and abs(float(r['estimate'])+.2)<1e-12 for r in joint))
            with (shared/'membership.csv').open() as stream:
                kept = {r['row_id'] for r in csv.DictReader(stream) if r['analysis']=='common_separator_floor'
                        and r['panel']=='vocal' and r['included']=='True'}
            self.assertEqual(kept,{identified})
