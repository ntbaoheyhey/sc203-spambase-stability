import csv,tempfile,unittest
from pathlib import Path
from w4_inputs import resolve,presence_tables,sha


class W4InputTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.sample={f'i{i}':dict(source_id=f's{i}') for i in range(2)}
        self.rows=[dict(item_id=item,source_id=v['source_id'],version=arm,ear=ear,code='E3',present='1')
            for item,v in self.sample.items() for arm in ['X','V','Cv','S'] for ear in ['primary_DSP','ViSQOL_shared_headroom']]
        self.sheet=[dict(item_id=item,source_id=v['source_id'],code='E3',output_codes_present='1') for item,v in self.sample.items()]
        self.pin={};self.write()

    def tearDown(self):self.tmp.cleanup()

    def write(self):
        for name,rows in [('presence',self.rows),('sheet',self.sheet)]:
            p=self.root/(name+'.csv')
            with p.open('w',newline='') as f:
                w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
            self.pin[name]=dict(filename=p.name,sha256=sha(p))

    def test_exact_and_hash_bound(self):
        a,b=presence_tables(self.pin,self.sample,'E3',self.root)
        self.assertEqual((len(a),len(b)),(16,2))
        self.pin['presence']['sha256']='0'*64
        with self.assertRaises(AssertionError):presence_tables(self.pin,self.sample,'E3',self.root)

    def test_missing_and_duplicate_identity(self):
        self.rows[-1]=dict(self.rows[0]);self.write()
        with self.assertRaises(AssertionError):presence_tables(self.pin,self.sample,'E3',self.root)

    def test_source_and_sheet_mismatch(self):
        self.rows[0]['source_id']='other';self.write()
        with self.assertRaises(AssertionError):presence_tables(self.pin,self.sample,'E3',self.root)
        self.rows[0]['source_id']='s0';self.sheet[0]['output_codes_present']='0';self.write()
        with self.assertRaises(AssertionError):presence_tables(self.pin,self.sample,'E3',self.root)

    def test_ambiguous_and_traversal_rejected(self):
        other=self.root/'other';other.mkdir();(other/'presence.csv').write_bytes((self.root/'presence.csv').read_bytes())
        with self.assertRaises(AssertionError):resolve(self.pin['presence'],self.root)
        with self.assertRaises(AssertionError):resolve(dict(filename='../presence.csv',sha256='0'*64),self.root)


if __name__=='__main__':unittest.main()
