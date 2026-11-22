"""Regression checks for the EXT shard membership, producer status and narrow private release."""
import json
from pathlib import Path
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'src/lanes/c3'), str(ROOT/'scripts/lanes/c3')]
from account_pool_c3 import validate_output_audience
from ext_shared_v35 import json_file, publish
from run_ext_shared_v35 import DESIGN, SHARDS, specification


class SharedExternalPanel(unittest.TestCase):
    def test_eight_complete_disjoint_shards(self):
        spec = specification('vanthinhh','sc203-c3-v34-ext-shared-s001-r1', list(SHARDS), 3000, [])
        self.assertEqual(len({r['row_id'] for r in spec['items']}),160)
        for shard in SHARDS:
            rows = [r for r in spec['items'] if r['shard_id']==shard]
            self.assertEqual((len(rows),len({r['source_id'] for r in rows})),(20,5))
            for r in rows:
                self.assertEqual(r['row_id'].rsplit('_deg',1)[1], str(('dark','xband','comp','volume').index(r['effect'])+1))

    def test_ready_and_missing_checkpoint(self):
        s = specification('vanthinhh','sc203-c3-v34-ext-shared-s001-r1',['s001'],3000,[])
        item = s['items'][1]
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder)
            r={k:item[k] for k in ('row_id','source_id','effect','prompt')}
            loc=dict(ref=s['ref'],version=1,path='ext_shared/items/'+item['row_id']+'/X.flac')
            r.update(status='READY',reason='',x=loc,s=loc,latent=loc)
            json_file(out/'items'/item['row_id']/'record.json',dict(design_commit=DESIGN,row=r,levels={'row_id':item['row_id']}))
            publish(s,out,time.monotonic(),1)
            manifest=json.loads((out/'s001.json').read_text())
            self.assertEqual(manifest['rows'][1],r)
            self.assertEqual(manifest['rows'][0]['status'],'PENDING')
            self.assertTrue(manifest['rows'][0]['reason'])
            self.assertIsNone(manifest['rows'][0]['x'])
            publish(s,out,time.monotonic(),1,final=True)
            manifest=json.loads((out/'s001.json').read_text())
            self.assertEqual(manifest['status'],'FINAL')
            self.assertEqual(manifest['rows'][0]['status'],'ERROR')

    def test_viewers_only_for_registered_shared_output(self):
        lease=dict(version=4,authority='C1',leases={'C2':['doanemily'],'C3':['vanthinhh'],'C4':['hoangan269']})
        valid='vanthinhh/sc203-c3-v34-ext-shared-s001-r1'
        validate_output_audience(lease,'kernel',valid,{'doanemily','hoangan269'})
        for kind,ref,people in [('dataset',valid,{'doanemily'}),('kernel',valid,{'public'}),
                                ('kernel',valid.replace('s001','s009'),{'hoangan269'})]:
            with self.assertRaises(AssertionError):validate_output_audience(lease,kind,ref,people)


if __name__=='__main__':
    unittest.main()
