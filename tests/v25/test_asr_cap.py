import ast
import copy
import hashlib
from pathlib import Path
from types import SimpleNamespace
import unittest
import torch
from asr_cap import capped_postprocessed,correct_record


class ASRCapTests(unittest.TestCase):
    def test_pinned_upstream_eos_removal(self):
        path=Path('generation_whisper_v4_57_1.py')
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),'f6cbc3599bcc8b9b5194b83c17c5d1dde568d38f6f6419caa2618cf39ec73949')
        tree=ast.parse(path.read_text())
        method=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=='generate_with_fallback')
        branch=[n for n in ast.walk(method) if isinstance(n,ast.If) and ast.unparse(n.test)=='seek_sequence[-1] == generation_config.eos_token_id']
        self.assertEqual(len(branch),1)
        code=compile(ast.fix_missing_locations(ast.Module(body=branch,type_ignores=[])),'pinned_eos_removal','exec')
        for raw,expected in [([8,9,50257],False),([9]*255+[50257],False),([9]*256,True),([50257],False)]:
            ns=dict(seek_sequence=torch.tensor(raw),generation_config=SimpleNamespace(eos_token_id=50257))
            exec(code,ns)
            ids=ns['seek_sequence'].tolist()
            self.assertEqual(capped_postprocessed(ids),expected)
            self.assertNotIn(50257,ids)

    def test_unknown_contract_fails_closed(self):
        for ids in [[8,50257],[50258,8],[9]*257,[-1],[1.0]]:
            with self.assertRaises(ValueError):capped_postprocessed(ids)
        with self.assertRaises(ValueError):capped_postprocessed([9],128)

    def test_score_correction_preserves_inputs(self):
        transcript=dict(text='one two three four five',token_ids=[8,9],truncated=True)
        original=dict(reference=copy.deepcopy(transcript),candidate=copy.deepcopy(transcript),scores=dict(cer=None,quality=.2),asr={})
        before=copy.deepcopy(original);corrected=correct_record(original)
        self.assertEqual(original,before)
        self.assertEqual(corrected['scores'],dict(cer=0.,quality=.2))
        self.assertEqual(corrected['reference']['text'],original['reference']['text'])
        original['candidate']['token_ids']=[9]*256
        self.assertEqual(correct_record(original)['asr']['reason'],'generation_token_cap')

    def test_short_reference_stays_na(self):
        row=dict(reference=dict(text='hi',token_ids=[8],truncated=True),candidate=dict(text='hi',token_ids=[8],truncated=True),scores=dict(cer=None,quality=0),asr={})
        self.assertIsNone(correct_record(row)['scores']['cer'])


if __name__=='__main__':unittest.main()
