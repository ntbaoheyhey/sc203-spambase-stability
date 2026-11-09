"""Invented metadata regression cases; no official audio or model execution."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from common import artifact
from b1_collected_evidence import digest
from b1_selected_evidence import request, metric_value, reuse_fixed, verify_sample


class SelectedEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='selected-metadata-', dir='tmp')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.scorer = {'fixture': 'invented-runtime'}
        self.freeze = {'path':'fictional-freeze.json','sha256':'1'*64}
        self.row = dict(sample_id='fictional-1', source_id='fictional-source-1',
            attributes=['comp'], audio={b:{'sha256':str(i)*64}
                for i,b in enumerate(('input','vae','sonicmaster'),2)})
        self.audio = self.binary('candidate.bin', b'not-a-waveform')
        self.clean = self.binary('reference.bin', b'not-a-reference-waveform')
        self.cache = self.root/'scores'
        self.scalar = dict(ssim=.6, pq=7.5, kl_x1000=.8, attributes={'comp':.03})
        self.extra = dict(mr_stft=.2, lsd=.4)
        self.vector = [.01]*512
        pins = [self.metric(k,v) for k,v in
            [('scalar_pq',self.scalar),('supplementary',self.extra),('embedding',self.vector)]]
        archive = self.binary('float-archive.bin', b'fictional-archive')
        floats = self.document('float-receipt.json',dict(archive=archive))
        self.render_path = self.root/'render.json'
        render = dict(specification=dict(freeze=self.freeze, inputs={b:self.row['audio'][b]['sha256']
            for b in ('input','vae','sonicmaster')}, sample_id=self.row['sample_id'], attributes=['comp']),
            audio=self.audio, clean=self.clean, floats=floats)
        self.document('render.json', render)
        self.saved = dict(sample_id=self.row['sample_id'], source_id=self.row['source_id'],
            sample_sha256=digest(self.row), freeze=self.freeze,
            evidence=pins+[artifact(self.render_path)], embedding=self.vector,
            scores=dict(ssim=.6,pq=7.5,kl_x1000=.8,comp=.03,**self.extra))

    def binary(self,name,raw):
        p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
        return artifact(p)

    def document(self,name,value):
        return self.binary(name,(json.dumps(value,sort_keys=True)+'\n').encode())

    def metric(self,kind,value):
        expected=request(kind,self.audio,self.clean,['comp'],self.scorer)
        path=Path('scores')/kind/digest(expected)/'result.json'
        pin=self.document(path,dict(request=expected,value=value,audio=self.audio,
            clean=None if kind=='embedding' else self.clean))
        self.document(path.with_name('complete.json'),dict(result_sha256=pin['sha256']))
        return pin

    def verify(self,saved=None,row=None):
        return verify_sample(saved or self.saved,row or self.row,self.freeze,self.scorer,
            self.render_path,[self.cache],self.clean)

    def test_valid_complete_lineage(self):
        self.assertEqual(self.verify()['audio'],self.audio)

    def test_flattened_score_change_rejected(self):
        bad=copy.deepcopy(self.saved);bad['scores']['ssim']+=.1
        with self.assertRaisesRegex(ValueError,'values differ'):self.verify(bad)

    def test_embedding_change_rejected(self):
        bad=copy.deepcopy(self.saved);bad['embedding'][0]=.7
        with self.assertRaisesRegex(ValueError,'values differ'):self.verify(bad)

    def test_test_row_swap_rejected(self):
        bad=copy.deepcopy(self.row);bad['source_id']='another-source'
        with self.assertRaisesRegex(ValueError,'identity differs'):self.verify(row=bad)

    def test_changed_freeze_rejected(self):
        bad=copy.deepcopy(self.saved);bad['freeze']['sha256']='9'*64
        with self.assertRaisesRegex(ValueError,'identity differs'):self.verify(bad)

    def test_score_seal_change_rejected(self):
        pin=self.saved['evidence'][0]
        Path(pin['path']).with_name('complete.json').write_text('{}')
        with self.assertRaisesRegex(ValueError,'completion differs'):self.verify()

    def test_changed_audio_rejected(self):
        Path(self.audio['path']).write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError,'hash differs'):self.verify()

    def test_identical_fixed_score_reused_without_call(self):
        value,pin,called=reuse_fixed('scalar_pq',self.audio,self.clean,['comp'],self.scorer,self.cache)
        self.assertEqual(value,self.scalar);self.assertEqual(pin,self.saved['evidence'][0]);self.assertFalse(called)

    def test_altered_runtime_has_no_cache_hit(self):
        self.assertIsNone(reuse_fixed('scalar_pq',self.audio,self.clean,['comp'],{'fixture':'other'},self.cache))

    def test_pending_fixed_intent_refuses_repeat(self):
        other=dict(fixture='pending-runtime')
        expected=request('scalar_pq',self.audio,self.clean,['comp'],other)
        self.document(Path('scores')/'scalar_pq'/digest(expected)/'intent.json',{})
        with self.assertRaisesRegex(RuntimeError,'Ambiguous fixed score'):
            reuse_fixed('scalar_pq',self.audio,self.clean,['comp'],other,self.cache)

    def test_receipt_from_another_cache_refused(self):
        with self.assertRaisesRegex(ValueError,'outside'):
            metric_value(self.saved['evidence'][0],request('scalar_pq',self.audio,self.clean,['comp'],self.scorer),
                [self.root/'not-this-cache'])


if __name__=='__main__':unittest.main()
