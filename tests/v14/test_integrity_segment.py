import hashlib
import json
import subprocess
import sys
from pathlib import Path
sys.path.insert(0, 'tools')
from precommit_integrity import check_staged, text_findings

def git(root,*args):
    return subprocess.check_output(['git',*args],cwd=root,stderr=subprocess.DEVNULL).decode().strip()

def init(root):
    git(root,'init');git(root,'config','user.email','fixture@example.invalid');git(root,'config','user.name','Fixture')
    (root/'registry').mkdir();(root/'a.txt').write_text('a');(root/'b.txt').write_text('b')

def row(root,rid='first'):
    return {'run_id':rid,'artifacts':[{'path':p,'sha256':hashlib.sha256((root/p).read_bytes()).hexdigest()} for p in ('a.txt','b.txt')]}

def test_new_segment_pins_and_append_only(tmp_path):
    init(tmp_path);p=tmp_path/'registry/v14-runs.jsonl';p.write_text(json.dumps(row(tmp_path))+'\n')
    git(tmp_path,'add','.');git(tmp_path,'commit','-m','first')
    (tmp_path/'a.txt').write_text('changed');git(tmp_path,'add','a.txt')
    assert any(e[1]=='pinned_artifact_changed_without_supersede' for e in check_staged(tmp_path))
    p.write_text('');git(tmp_path,'add',str(p))
    assert any(e[1]=='not_append_only' for e in check_staged(tmp_path))

def test_supersede_does_not_exempt_other_pins(tmp_path):
    init(tmp_path);p=tmp_path/'registry/runs.jsonl';original=row(tmp_path);p.write_text(json.dumps(original)+'\n')
    git(tmp_path,'add','.');git(tmp_path,'commit','-m','first');commit=git(tmp_path,'rev-parse','HEAD')
    (tmp_path/'a.txt').write_text('second')
    r={'run_id':'second','supersedes':'first','supersede_reason':'new a version','superseded_artifacts':[dict(original['artifacts'][0],historical_commit=commit)],'artifacts':[row(tmp_path)['artifacts'][0]]}
    with p.open('a') as f:f.write(json.dumps(r)+'\n')
    git(tmp_path,'add','.');assert not check_staged(tmp_path);git(tmp_path,'commit','-m','second')
    (tmp_path/'b.txt').write_text('tampered');git(tmp_path,'add','b.txt')
    assert any(e[0]=='b.txt' for e in check_staged(tmp_path))

def test_staged_scan_reads_index_not_worktree(tmp_path):
    init(tmp_path);git(tmp_path,'add','.');git(tmp_path,'commit','-m','first')
    p=tmp_path/'new.log';p.write_text('/'+'/'.join(['Users','fixture','secret-path']))
    git(tmp_path,'add','new.log');p.write_text('<HOME>/secret-path')
    assert ['new.log','absolute_path'] in check_staged(tmp_path)
