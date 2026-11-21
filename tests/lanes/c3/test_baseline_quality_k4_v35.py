import csv
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np


class BaselineQualityK4(unittest.TestCase):
    def test_original_batches_join_on_the_same_224_variants_and_shared_source_draws(self):
        modules=Path(__file__).resolve().parents[3]/'src/lanes/c3'
        with patch.object(sys,'path',[str(modules),*sys.path]),TemporaryDirectory() as temp:
            import baseline_quality_k4_v35 as k4
            root=Path(temp)
            members,ref_vectors,transported,legacy={},{},[],[]
            batch_rows={name:[] for name in ('post4','post28','dft','extras')}
            for i in range(32):
                for j in range(7):
                    key,sid=f'{i:02}-{j}',f'{i:02}'
                    members[key]=dict(source_id=sid)
                    clean=np.zeros(512);clean[:2]=[i/32,(i%5)/5]
                    ref_vectors[key,'C']=ref_vectors[key,'S']=clean
                    anchor={'pq':4.+j/10,'visqol':3.+i/100}
                    if i<4:
                        legacy.append(dict(row_id=key,source_id=sid,arm='S',split='DEV_FIT',score_support=[0,1320960],
                                           audiobox=dict(PQ=anchor['pq']),visqol=dict(value=anchor['visqol'])))
                    else:
                        transported.extend([key,sid,metric,value] for metric,value in anchor.items())
                    for arm,scale in [('POST',1.),('DFT0_SONIC',2.)]:
                        shift=scale*(i/100+j/1000)
                        vector=clean.copy();vector[2]=scale/10
                        for metric,val in [('pq',anchor['pq']+shift),('visqol',anchor['visqol']-shift),('clap',vector.tolist())]:
                            if metric=='clap' or (metric=='visqol' and (arm=='DFT0_SONIC' or i>=4)):
                                name='extras'
                            elif arm=='DFT0_SONIC':
                                name='dft'
                            else:
                                name='post4' if i<4 else 'post28'
                            batch_rows[name].append(dict(row_id=key,source_id=sid,arm=arm,component=metric,
                                                         values={metric:val},plan_id=name))
            raw_path=root/'ref/c3-v33-devfit-scores'
            raw_path.mkdir(parents=True)
            (raw_path/'result.json').write_text(json.dumps(dict(status='COMPLETE',split_lock_sha256='split',rows=legacy)))
            batches=[]
            for name,rows in batch_rows.items():
                folder=root/name/'batch_v34'
                folder.mkdir(parents=True)
                (folder/'scores.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
                (folder/'result.json').write_text(json.dumps(dict(status='COMPLETE',failures=[],split_lock='split',
                                                   plan_id=name,requested=len(rows),complete=len(rows))))
                batches.append(dict(ref='fixture/'+name,arms=sorted({r['arm'] for r in rows}),
                                    components=sorted({r['component'] for r in rows}),plan_id=name,requested=len(rows)))
            repeats=8
            sample=np.random.default_rng(k4.SEED).integers(32,size=(repeats,32))
            published=[]
            for arm,scale in [('POST',1.),('DFT0_SONIC',2.)]:
                per_source=scale*(np.arange(32)/100+.003)
                for metric,sign in [('pq',1.),('visqol',-1.),('fad_clap',0.)]:
                    if metric=='fad_clap':
                        point=lo=hi=(scale/10)**2
                    else:
                        point=sign*per_source.mean()
                        lo,hi=np.quantile(sign*per_source[sample].mean(axis=1),[.025,.975])
                    published.append(dict(arm=arm,metric=metric,reference='S',scope='DEV_FIT32',n_sources=32,n_pairs=224,
                                          mean=point,lo=lo,hi=hi))
            plan=dict(commit='release',published=published,batches=batches,reference_scalars=transported)
            spec=dict(rows=members,lock='split',e2_reference='fixture/ref',baseline_quality_k4=plan)
            with patch.object(k4,'original_vectors',return_value=ref_vectors),patch.object(k4,'DRAWS',repeats):
                out=root/'out'
                k4.verify_baseline_quality(spec,root,out)
                with (out/'baseline_quality_k4.csv').open() as stream: report=list(csv.DictReader(stream))
                self.assertEqual(len(report),6)
                self.assertTrue(all(r['k4_status']=='MATCH' and r['draws']=='8' for r in report))
                published[0]['lo']+=.2
                k4.verify_baseline_quality(spec,root,out)
                with (out/'baseline_quality_k4.csv').open() as stream:
                    failures=[(r['arm'],r['metric']) for r in csv.DictReader(stream) if r['k4_status']=='REVIEW']
                self.assertEqual(failures,[('POST','pq')])
