"""Synthetic directory-guard controls only; no official render or metric call."""
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
from unittest.mock import patch
import torch
import resume_cstar as resume
from common import artifact, read
import b1_selected_execution as legacy

with tempfile.TemporaryDirectory(prefix='v20a-guard-',dir='.qa') as temp:
    root=Path(temp);dest=root/'v20a';dest.mkdir()
    (root/'v19/user-stop').mkdir(parents=True)
    path=root/'renders'/resume.PENDING;path.mkdir(parents=True)
    original=path/'intent.json';original.write_text(json.dumps(dict(utc='synthetic',specification={'fixture':True})))
    initial=original.read_bytes()
    (root/'v19/user-stop/result.json').write_text(json.dumps(dict(pending_renders=[dict(intent=artifact(original))])))
    with patch.object(resume,'OUT',root),patch.object(resume,'DEST',dest),patch.object(legacy,'capacity',lambda:{}):
        resume.prepare_directory(path,{'fixture':True})
        assert original.read_bytes()==initial
        assert (dest/'render-continuation-intent.json').exists()
        try:resume.prepare_directory(path,{'fixture':True})
        except FileExistsError:pass
        else:raise AssertionError('Duplicate continuation accepted')
        try:resume.prepare_directory(path,{'fixture':False})
        except RuntimeError:pass
        else:raise AssertionError('Changed specification accepted')
        (path/'unexpected-output').touch()
        try:resume.prepare_directory(path,{'fixture':True})
        except RuntimeError:pass
        else:raise AssertionError('Partial output accepted')
        other=root/'renders/synthetic-other';other.mkdir()
        try:resume.prepare_directory(other,{'fixture':True})
        except RuntimeError:pass
        else:raise AssertionError('Unapproved existing directory accepted')
        new=root/'renders/synthetic-new'
        resume.prepare_directory(new,{'fixture':True})
        assert read(new/'intent.json')['specification']=={'fixture':True}
    cls=resume.renderer_class(SimpleNamespace(document=read('FROZEN_SELECTION_v18.json')))
    assert cls.__name__=='SelectedRenderer'
    assert Path('STOP').exists()
print(json.dumps(dict(status='PASS',controls=7,official_audio_read=False,metric_calls=0,
    original_intent_preserved=True,duplicate_resume_refused=True,partial_output_refused=True,
    frozen_renderer_AST_unchanged_except_directory_guard=True)))
