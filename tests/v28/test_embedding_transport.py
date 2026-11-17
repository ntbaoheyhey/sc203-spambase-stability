"""Run only on Kaggle: exact values and both production FAD entrypoints."""
import base64
import copy
import hashlib
import json
import os
from pathlib import Path
import random
import struct
import sys
import tempfile
import types
import unittest
from unittest.mock import patch
import zlib
from embedding_transport import canonical_sha, encode_chunks, decode_embeddings
from embedding_transport_worker import main as stage_main


class TransportTests(unittest.TestCase):
    def data(self, n, arms):
        rng = random.Random(20261117)
        values = {a:{arm:[[rng.uniform(-1,1) for _ in range(512)] for _ in range(n)]
                     for arm in arms} for a in ['raw','aligned']}
        values['raw'][arms[0]][0][:3] = [1/3, -0.0, 1.0000000000000002]
        self.assertNotEqual(struct.unpack('<f',struct.pack('<f',1/3))[0],1/3)
        return values

    def stage(self, root, values, n, arms):
        chunks = encode_chunks(values,arms,n); prior=Path.cwd()
        for chunk in chunks:
            folder=root/chunk['alignment'];folder.mkdir(parents=True)
            try:
                os.chdir(folder)
                stage_main(dict(chunk=chunk,embeddings_sha256=canonical_sha(values)))
                result=json.loads(Path('embedding-transport/result.json').read_text())
                self.assertFalse(result['metrics_computed'])
            finally: os.chdir(prior)
        return dict(encoding='float64-le-mounted-shards-lossless',shape=[2,3,n,512],
            arm_order=arms,alignment_order=['raw','aligned'],
            chunks=[{k:v for k,v in c.items() if k!='payload'} for c in chunks])

    def test_exact64_roundtrip(self):
        arms=['C','S_on','S_off'];v=self.data(64,arms)
        with tempfile.TemporaryDirectory() as temp:
            p=self.stage(Path(temp),v,64,arms)
            got=decode_embeddings(p,canonical_sha(v),temp)
            self.assertEqual(got,v);self.assertEqual(canonical_sha(got),canonical_sha(v))

    def test_exact56_roundtrip(self):
        arms=['C','candidate','baseline'];v=self.data(56,arms)
        with tempfile.TemporaryDirectory() as temp:
            p=self.stage(Path(temp),v,56,arms)
            self.assertEqual(decode_embeddings(p,canonical_sha(v),temp),v)

    def test_reject_corrupt_binary(self):
        arms=['C','candidate','baseline'];v=self.data(56,arms)
        with tempfile.TemporaryDirectory() as temp:
            p=self.stage(Path(temp),v,56,arms)
            path=Path(temp)/'raw'/p['chunks'][0]['path'];raw=bytearray(path.read_bytes());raw[0]^=1;path.write_bytes(raw)
            with self.assertRaises(AssertionError):decode_embeddings(p,canonical_sha(v),temp)

    def test_reject_wrong_canonical_hash(self):
        arms=['C','candidate','baseline'];v=self.data(56,arms)
        with tempfile.TemporaryDirectory() as temp:
            p=self.stage(Path(temp),v,56,arms)
            with self.assertRaises(AssertionError):decode_embeddings(p,'0'*64,temp)

    def forward(self, module, contract, function, n, arms):
        import importlib
        worker=importlib.import_module(module);v=self.data(n,arms);seen=[]
        def fad(embeddings,start,stop):
            self.assertEqual(embeddings,v);self.assertEqual((start,stop),(0,1000))
            seen.append(canonical_sha(embeddings));return dict(records=[dict(draw=0,raw=0.0,aligned=0.0)])
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);p=self.stage(root/'inputs',v,n,arms);prior=Path.cwd();work=root/'work';work.mkdir()
            try:
                os.chdir(work)
                Path('pinned_fad.py').write_text('pinned fixture');Path(contract+'.py').write_text('contract fixture')
                sha=lambda x:hashlib.sha256(Path(x).read_bytes()).hexdigest()
                spec=dict(item='k1plus' if n==64 else 'k5',part=0,start=0,stop=1000,draws=10000,seed=20261117,
                    source_ids=[str(i) for i in range(n)],selection_source_ids=['excluded'],chosen='chosen',baseline='baseline',
                    pilot_gate_sha256='gate',cohort_sha256='cohort',evaluator_binding='evaluator',
                    embedding_payload=p,embeddings_sha256=canonical_sha(v),pinned_fad_sha256=sha('pinned_fad.py'),
                    contract_sha256=sha(contract+'.py'))
                fake=types.ModuleType(contract);setattr(fake,function,fad)
                with patch.dict(sys.modules,{contract:fake}),patch('embedding_transport.decode_embeddings',
                    side_effect=lambda packed,digest:decode_embeddings(packed,digest,root/'inputs')):
                    worker.main(spec)
                self.assertEqual(seen,[canonical_sha(v)])
            finally:os.chdir(prior)

    def test_scale_worker_forwards_exact_values(self):
        self.forward('scale_fad_worker','scale_contract','fad_shard',64,['C','S_on','S_off'])

    def test_heldout_worker_forwards_exact_values(self):
        self.forward('heldout_fad_worker','heldout_scale_contract','heldout_fad_shard',56,['C','candidate','baseline'])
