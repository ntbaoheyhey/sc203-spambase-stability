"""Kaggle-only K7 entrypoint check; previously passed six checks are not rerun."""
import hashlib
import importlib
import os
from pathlib import Path
import sys
import tempfile
import types
from unittest.mock import patch
from test_embedding_transport import TransportTests
from embedding_transport import canonical_sha, decode_embeddings


class K7TransportTests(TransportTests):
    def test_k7_worker_forwards_exact_values(self):
        arms=['C','candidate','baseline'];v=self.data(56,arms);seen=[]
        contract=types.ModuleType('k7_scale_contract')
        def validate(item,chosen,baseline):
            self.assertEqual((item,chosen,baseline),('k7b','L_grid','W_grid'))
        contract.validate_contrast=validate
        helper=types.ModuleType('heldout_scale_contract')
        def fad(embeddings,start,stop):
            self.assertEqual(embeddings,v);self.assertEqual((start,stop),(0,1000))
            seen.append(canonical_sha(embeddings));return dict(records=[dict(draw=0,raw=0.0,aligned=0.0)])
        helper.heldout_fad_shard=fad
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);packed=self.stage(root/'inputs',v,56,arms);prior=Path.cwd();work=root/'work';work.mkdir()
            try:
                os.chdir(work)
                for name in ['pinned_fad.py','k7_scale_contract.py','heldout_scale_contract.py']:Path(name).write_text('unchanged contract fixture')
                sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
                spec=dict(item='k7b',chosen='L_grid',baseline='W_grid',part=0,start=0,stop=1000,draws=10000,seed=20261117,
                    source_ids=[str(i) for i in range(56)],selection_source_ids=['excluded-'+str(i) for i in range(8)],
                    pilot_gate_sha256='gate',cohort_sha256='cohort',evaluator_binding='evaluator',
                    embedding_payload=packed,embeddings_sha256=canonical_sha(v),pinned_fad_sha256=sha('pinned_fad.py'),
                    contract_sha256=sha('k7_scale_contract.py'),fad_helper_sha256=sha('heldout_scale_contract.py'))
                with patch.dict(sys.modules,{'k7_scale_contract':contract,'heldout_scale_contract':helper}),patch(
                    'embedding_transport.decode_embeddings',side_effect=lambda p,h:decode_embeddings(p,h,root/'inputs')):
                    importlib.import_module('k7_scale_fad_worker').main(spec)
                self.assertEqual(seen,[canonical_sha(v)])
            finally:os.chdir(prior)
