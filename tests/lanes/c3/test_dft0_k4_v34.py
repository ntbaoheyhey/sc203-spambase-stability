import csv
import importlib
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


class DirectDFT0Check(unittest.TestCase):
    def test_check_reads_the_correct_strength_and_detects_a_changed_interval(self):
        modules=Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]):
            k4=importlib.import_module('scalar_k4_v34')
        members,records={}, {'candidate':[],'baseline':[]}
        delta={'pq':.05,'mel_ssim':.1,'mmsnr':.25}
        for s in range(32):
            for v in range(7):
                sid,key=f'{s:02}',f'{s:02}-{v}'
                single=(17<=s<27 and v<2) or (s==27 and v==0)
                members[key]=dict(source_id=sid,vocal_label='vocal' if s<17 else 'instrumental',
                                  types=['dark' if single else 'noise'],hidden_clipping=[False])
                for arm in [*k4.ARMS,'DFT0_SONIC']:
                    slug='baseline' if arm=='DFT0_SONIC' else 'candidate'
                    for component,metrics in [('pq',('pq',)),('fast',('mel_ssim','mmsnr'))]:
                        shifts=delta if arm=='IAD_SONIC_w0250' else {m:0. if slug=='baseline' else 3. for m in metrics}
                        values={m:s+v/7+shifts[m] for m in metrics}
                        records[slug].append(dict(row_id=key,source_id=sid,arm=arm,component=component,plan_id=slug,values=values))
        spec=dict(members=members,lock='split',original='owner/candidate',dft0='owner/baseline',published='owner/summary')
        with TemporaryDirectory() as tmp, patch.object(k4,'DRAWS',32):
            root=Path(tmp)
            for slug,batch in records.items():
                path=root/slug/'batch_v34'
                path.mkdir(parents=True)
                (path/'result.json').write_text(json.dumps(dict(status='COMPLETE',split_lock='split',plan_id=slug,
                                                               requested=len(batch),complete=len(batch),failures=[])))
                (path/'scores.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in batch))
            table=root/'summary/devfit32/e3_paired.csv'
            table.parent.mkdir(parents=True)
            rows=[]
            for scope,n,pairs in [('DEV_FIT32',32,224),('FOCUS_union',28,140)]:
                for m,d in delta.items():
                    rows.append(dict(scope=scope,label='',arm='IAD_SONIC_w0250',reference='DFT0_SONIC',metric=m,
                                     mean_delta=d,lo=d,hi=d,coverage='FULL',n_sources=n,n_pairs=pairs,draws=32,seed=k4.SEED))
            rows[-1]['hi']+=.25
            with table.open('w',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=rows[0])
                writer.writeheader()
                writer.writerows(rows)
            k4.check_dft0(spec,root,root)
            with (root/'dft0_k4.csv').open() as f:
                verified=list(csv.DictReader(f))
            self.assertEqual([r['k4_status'] for r in verified],['MATCH']*5+['REVIEW'])
            self.assertAlmostEqual(float(verified[-1]['max_abs_difference']),.25)
