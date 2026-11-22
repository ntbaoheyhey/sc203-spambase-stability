"""Outcome-blind controls for C1-185 on the production comparison and registered roster."""
from pathlib import Path
from contextlib import nullcontext
import csv
import json
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'src/lanes/c3'),str(ROOT/'scripts/lanes/c3')]
import sonic_recording_identity_v35 as identity
import run_sonic_recording_identity_v35 as launcher
from run_sonic_recording_identity_v35 import specification


class RecordingIdentity(unittest.TestCase):
    def check(self, left, right, starts):
        result,private=identity.compare(left,right,*starts)
        verification=identity.verify_decision(left,right,*starts,result,private)
        self.assertTrue(verification)
        self.assertLessEqual(result['usable_frames'],result['checked_frames'])
        self.assertTrue({'rho','gain','residual','whole','active'}.isdisjoint(result))
        return result

    def test_only_seven_authorised_pairs_and_original_deg1(self):
        spec,refs=specification('vanthinhh','sc203-c3-v34-val-train-recording-id7-fixture')
        self.assertEqual((len(spec['pairs']),len(spec['sources'])),(7,11))
        self.assertEqual(sum('stage' in r for r in spec['sources'].values()),2)
        self.assertEqual(len(refs),2)
        spec['sources']['1557846']['group']='v33_protected'
        with self.assertRaisesRegex(ValueError,'Ineligible'):
            identity.validate_scope(spec)

    def test_parquet_projects_only_validated_ordinal_and_clean_column(self):
        row=dict(split='train',title='fixture',row_id='selected_deg1',parquet='data/00001.parquet',
                 row0=4,start=2,end=32,duration=61)
        requested=[('id','meta'),('gt_flac',)]
        meta=dict(split='train',source_id='selected',name='fixture',clip_start=2,clip_end=32,duration=61)
        def read_group(group,columns,*,use_threads):
            self.assertEqual((group,use_threads),(1,False))
            self.assertEqual(tuple(columns),requested.pop(0))
            def take(indices):
                self.assertEqual(indices,[1])
                values={'id':row['row_id'],'meta':meta,'gt_flac':b'synthetic'}
                return {k:[SimpleNamespace(as_py=lambda v=values[k]:v)] for k in columns}
            return SimpleNamespace(take=take)
        parquet=SimpleNamespace(num_row_groups=2, metadata=SimpleNamespace(
            row_group=lambda i:SimpleNamespace(num_rows=3)),read_row_group=read_group)
        fs=SimpleNamespace(open=lambda url,mode:nullcontext(None))
        pq=SimpleNamespace(ParquetFile=lambda stream:parquet)
        modules={'pyarrow':SimpleNamespace(parquet=pq),'pyarrow.parquet':pq,
                 'huggingface_hub':SimpleNamespace(HfFileSystem=lambda token:fs)}
        with patch.dict(sys.modules,modules), patch.object(identity,'decode',return_value=('pcm','digest')) as decoder:
            actual=identity.read_sources({'sources':{'selected':row}},Path('.'))
            self.assertEqual(actual,({'selected':'pcm'},{'selected':'digest'},{'selected':'original_parquet'},{}))
            decoder.assert_called_once_with(b'synthetic')
            self.assertFalse(requested)
            requested.append(('id','meta'));meta['split']='val'
            waves,_,_,errors=identity.read_sources({'sources':{'selected':row}},Path('.'))
            self.assertFalse(waves)
            self.assertIn('Wrong original row',errors['selected'])
            decoder.assert_called_once()

    def test_short_exact_stereo_after_nominal_and_subsample_alignment(self):
        rate=identity.RATE; rng=np.random.default_rng(185)
        master=rng.integers(-2**26,2**26,(10*rate+19,2),dtype=np.int32)
        left=master[:8*rate]; right=master[3*rate+7:10*rate+7]
        r=self.check(left,right,(0,3))
        self.assertEqual((r['verdict'],r['reason']),('VERIFIED_MATCH','EXACT_ACTIVE_STEREO_PCM'))
        self.assertEqual(r['residual_lag_frames_44100'],7)
        self.assertEqual(r['checked_frames'],5*rate-7)
        self.assertEqual((r['val_begin_frame'],r['train_begin_frame']),(3*rate+7,3*rate))
        r=self.check(right,left,(3,0))
        self.assertEqual(r['residual_lag_frames_44100'],-7)
        exact=self.check(left,master[3*rate:10*rate],(0,3))
        self.assertEqual(exact['checked_frames'],5*rate)
        self.assertEqual(exact['usable_frames'],5*rate)

    def test_gain_and_polarity_need_twenty_active_seconds(self):
        rate=identity.RATE; rng=np.random.default_rng(346)
        x=rng.integers(-2**26,2**26,(22*rate,2),dtype=np.int32)
        r=self.check(x,-2*x,(0,0))
        self.assertEqual((r['verdict'],r['reason']),('VERIFIED_MATCH','ALIGNED_ACTIVE_V14'))
        short=self.check(x[:5*rate],-2*x[:5*rate],(0,0))
        self.assertEqual(short['reason'],'SUB20_NO_EXACT_PCM')
        silent=x*0;silent[-rate:]=x[-rate:]
        weak=self.check(silent,2*silent,(0,0))
        self.assertEqual(weak['verdict'],'UNRESOLVED')
        self.assertEqual(weak['usable_frames'],rate)
        zero=self.check(x*0,x*0,(0,0))
        self.assertEqual((zero['verdict'],zero['usable_frames']),('UNRESOLVED',0))

    def test_different_aligned_audio_leaves_recording_origin_open(self):
        rate=identity.RATE;rng=np.random.default_rng(101)
        x=rng.integers(-2**26,2**26,(23*rate,2),dtype=np.int32)
        y=rng.integers(-2**26,2**26,x.shape,dtype=np.int32)
        r=self.check(x,y,(0,0))
        self.assertEqual(r['verdict'],'DIFFERENT_ALIGNED_AUDIO')
        self.assertIn('RECORDING_LINK_UNRESOLVED',r['reason'])

    def test_worker_and_collection_keep_all_seven_pairs_and_private_evidence(self):
        owner='vanthinhh'; name='sc203-c3-v34-val-train-recording-id7-fixture'
        spec,_=specification(owner,name)
        sid,tid='1808180','1534935'
        master=np.random.default_rng(3).integers(-2**25,2**25,(31*identity.RATE,2),dtype=np.int32)
        waves={sid:master[:-identity.RATE],tid:master[identity.RATE:]}
        absent={s:'private-error-sentinel' for s in spec['sources'] if s not in waves}
        with TemporaryDirectory() as tmp:
            tmp=Path(tmp); cwd=tmp/'kaggle/working'
            (cwd.parent/'input').mkdir(parents=True)
            folder=tmp/'sonic_eval_v35'/name; folder.parent.mkdir()
            with patch.object(Path,'cwd',return_value=cwd), patch.object(identity,'read_sources',
                    return_value=(waves,{s:'f'*64 for s in waves},{s:'original_parquet' for s in waves},absent)):
                identity.main(spec,folder)
            with (folder/'pairs.csv').open(newline='') as f: rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),7)
            matched,=[r for r in rows if r['verdict']=='VERIFIED_MATCH']
            self.assertEqual((matched['val_id'],matched['train_id'],matched['verification']),
                             (sid,tid,'NATIVE_STEREO_PCM_SHA256'))
            self.assertEqual(float(matched['usable_seconds']),29)
            summary=json.loads((folder/'result.json').read_text())
            self.assertEqual((summary['status'],summary['n_checked'],summary['n_unique_clean_rows']),('PARTIAL',1,2))
            self.assertNotIn('private-error-sentinel',(folder/'pairs.csv').read_text()+(folder/'result.json').read_text())
            self.assertIn('private-error-sentinel',(folder/'private_diagnostics.json').read_text())
            ledger=folder.parent.parent/'RUNS.csv'
            with (ROOT/'outputs/lanes/c3/RUNS.csv').open() as original: ledger.write_text(original.readline())
            with patch.object(launcher,'OUT',folder.parent), patch.object(launcher,'collect',
                    return_value=('COMPLETE',{'pairs.csv','result.json'})) as fetch:
                launcher.collect_identity(owner,name)
                launcher.collect_identity(owner,name)
                self.assertEqual(fetch.call_args.args[2],{'pairs.csv','result.json'})
            with ledger.open(newline='') as f: logged,=csv.DictReader(f)
            self.assertEqual((logged['n_sources'],logged['gpu_hours']),('2','0'))
