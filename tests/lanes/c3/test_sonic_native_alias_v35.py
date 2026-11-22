"""Read C1-174's two native score components through the registered VAL table entry point."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'src/lanes/c3'), str(ROOT/'scripts/lanes/c3')]
from run_sonic_eval_v35 import SHARDS, stage_spec
from run_sonic_val_tables_v35 import fixture_inputs
from sonic_native_cache_v35 import BLEND_FREEZE, EVALUATION_ROSTER, NATIVE_SCORER, identity, read_aliased_x
from sonic_val_tables_v35 import evaluation_tables


def save(path, value):
    path.write_text(json.dumps(value))


class NativeAliasTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name)
        self.paths = dict(cache_dir=folder, stage_path=folder/'stage.json', shared_path=folder/'shared.json',
                          blend_paths=[folder/'blend.json',folder/'blend.json'])
        self.roster,_,self.mix,_ = fixture_inputs(stage_spec(SHARDS)['rows'])
        base = dict(role='held_out_for_design',version=1,scoring_support=[0,1320960])
        stage = dict(base,ref='owner/native',revision='revision',rows=[])
        shared = dict(base,dataset_revision='revision',stage_ref=stage['ref'],ref='owner/render',rows=[],
                      roster_sha256=EVALUATION_ROSTER)
        self.blend = dict(base,split='SONIC_VAL',freeze_commit=BLEND_FREEZE,dataset_revision='revision',
                          evaluation_roster_sha256=EVALUATION_ROSTER,rows=[],source_inputs={})
        scope = dict(role=base['role'],candidate='X',scorer_sha256=NATIVE_SCORER,roster_sha256=EVALUATION_ROSTER,
                     stage_ref=stage['ref'],revision='revision')
        self.status = dict(base,release='C1-174',recipe='fixture-recipe',population=scope,status='COMPLETE')
        self.records = []
        for mix in self.mix:
            if mix['arm'] != 'X':
                continue
            key = mix['row_id']
            labels = dict(row_id=key,source_id=mix['source_id'],status='READY')
            x = dict(ref=stage['ref'],path=f'{key}/X.flac',version=1,sha256=hashlib.sha256(key.encode()).hexdigest())
            native = dict(labels,x=x,c=dict(x,path=f'{key}/C.flac',sha256='c'*64))
            stage['rows'].append(native)
            released_x = dict(x,ref=shared['ref'],path='pr5/'+x['path'])
            shared['rows'].append(dict(labels,x=released_x))
            self.blend['rows'].append(dict(labels,alias_of='X',alpha=1.,audio=released_x))
            self.blend['source_inputs'][key] = dict(x=released_x)
            for part,fields in [('pq',['pq']),('fidelity',['mel_ssim','mmsnr'])]:
                self.records.append(dict(row_id=key,arm='X',component=part,values={k:mix[k] for k in fields},
                                         input_identity=identity(native,scope),recipe=self.status['recipe']))
        save(self.paths['stage_path'],stage)
        digest = hashlib.sha256(self.paths['stage_path'].read_bytes()).hexdigest()
        shared['stage_sha256'] = scope['stage_sha256'] = digest
        save(self.paths['shared_path'],shared)
        self.persist()

    def persist(self):
        folder = self.paths['cache_dir']
        save(folder/'status.json',self.status)
        save(self.paths['blend_paths'][0],self.blend)
        (folder/'records.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in self.records))

    def test_private_component_layout_preserves_full_matched_table(self):
        options = dict(faults=('dark',),analyses=('mixture',),draws=101)
        expected = evaluation_tables(self.roster,mixture=self.mix,**options)
        self.records.extend(self.records[:2])
        self.persist()
        other_arms = [r for r in self.mix if r['arm']!='X']
        result = evaluation_tables(self.roster,mixture=other_arms,native_x_batches=[self.paths],**options)
        self.assertEqual(result,expected)
        self.assertEqual(len(read_aliased_x(**self.paths)),3)

    def test_conflicting_checkpoint_and_unrelated_clean_reference(self):
        self.records.append(dict(self.records[0],values={'pq':987.}))
        self.persist()
        with self.assertRaisesRegex(ValueError,'Conflicting'):
            read_aliased_x(**self.paths)
        self.records.pop()
        self.records[0]['input_identity']['c']['sha256'] = '5'*64
        self.persist()
        with self.assertRaisesRegex(ValueError,'identity'):
            read_aliased_x(**self.paths)

    def test_missing_component_preserves_other_rows_and_complete_claim_is_checked(self):
        row = self.records.pop()
        self.persist()
        with self.assertRaisesRegex(ValueError,'lacks'):
            read_aliased_x(**self.paths)
        self.status['status'] = 'PARTIAL'
        self.persist()
        returned = {r['row_id']:r for r in read_aliased_x(**self.paths)}
        self.assertNotIn('mmsnr',returned[row['row_id']])
        self.assertTrue(all('pq' in r for r in returned.values()))

    def test_rejects_another_blend_input_or_selection_role(self):
        self.blend['rows'][0]['audio'] = dict(self.blend['rows'][0]['audio'],path='different.flac')
        self.persist()
        with self.assertRaisesRegex(ValueError,'original staged'):
            read_aliased_x(**self.paths)
        self.blend['role'] = 'separator_selection'
        self.persist()
        with self.assertRaisesRegex(ValueError,'evaluation blend'):
            read_aliased_x(**self.paths)


if __name__=='__main__':
    unittest.main()
