"""Start the explicitly requested v15 run without reading any credentials."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(8*1024*1024),b''):h.update(block)
    return h.hexdigest()
def put(path,value):
    with Path(path).open('x') as f:json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')
def git(*args):return subprocess.check_output(['git',*args],text=True).strip()
now=dt.datetime.now(dt.timezone.utc);stamp=now.strftime('%Y%m%dT%H%M%SZ')
assert not Path('STOP').exists()
assert git('branch','--show-current')=='research-v5-panel'
subprocess.run(['git','merge-base','--is-ancestor','6f1df45','HEAD'],check=True)
out=Path('outputs')/('v15_'+stamp);out.mkdir()
request=Path(sys.argv[1]).read_text();block=request.split('```',2)[1].strip('\n')
Path('docs/v15/OUTPUT').write_text(str(out)+'\n')
Path('docs/v15/PROMPT_v15.md').write_text(request)
locks={'docs/v11/PREREG_v11.md':'5771de80a3870902e44db1c7fd21214ae5510e6652b2266bbf8fce81ce709232','docs/v12/PREREG_v12.md':'fc2502d78cfba18952fc8c4a9fee93f12da9a2d5d57e93d3ed30973d9f680359','outputs/v11_20261107T134644Z/split-final.json':'7ea91bab684e62cedd53aaba3063a2f6aeb0ab69b3bdc9395e72e3a783f7b022'}
checks=[{'path':p,'expected':s,'actual':sha(p),'pass':sha(p)==s} for p,s in locks.items()]
gate={'utc':now.isoformat(),'confirmation_block_verbatim':block,'script_sha256_at_launch':sha(__file__),'pid':os.getpid(),'head':git('rev-parse','HEAD'),'ancestor_6f1df45':True,'stop':False,'locks':checks,'permissions':{'s1_create_one_more_attempt':False,'mps_float32_positional_embedding':False,'s2_local_archive_private_upload_lquangnhtt':True},'opening_t4_by_account':{'aajayagh':22.236671547642224,'lquangnhtt':1.456868022821111},'opening_total_t4_hours':23.693539570463336,'deadline_utc':'2026-11-09T00:00:00Z','remote_pr_verification':'pending; connector transport error; CLI fallback next','no_inference_or_metric_computed':True}
put(out/('run-gate-'+stamp+'.json'),gate)
assert all(c['pass'] for c in checks)
put(out/'inherited-state.json',{'utc':now.isoformat(),'git_status':git('status','--short'),'registry_sha256':sha('registry/runs.jsonl'),'inherited_uncommitted_registry_preserved':True,'signals_sent':False,'process_inventory':subprocess.check_output(['ps','-axo','pid,ppid,etime,comm'],text=True) .replace(str(Path.home()),'<HOME>')})
protected=list(Path('docs/v14/monday').rglob('*'))+[Path('output/pdf/sc203_monday_v14_final.pdf')]
put(out/'protected-monday-package.json',{'utc':now.isoformat(),'files':[{'path':str(p),'sha256':sha(p)} for p in protected if p.is_file()]})
old=Path('docs/v14/handoff/DONE')
if old.exists():
    pins={a['path'] for reg in [Path('registry/runs.jsonl'),Path('registry/v14-runs.jsonl')] for line in reg.read_text().splitlines() if line for r in [json.loads(line)] for a in r.get('artifacts',[])+r.get('metrics',[])}
    assert str(old) not in pins,'Pinned DONE requires versioned evidence instead of rename'
    dest=old.with_name('DONE_v14_'+stamp);old.rename(dest)
    put(out/'done-rename.json',{'old_path':str(old),'new_path':str(dest),'sha256':sha(dest),'reason':'Preserve old marker; v15 continuous run is separate.'})
put(out/'network-inventory-initial.json',{'utc':now.isoformat(),'before_startup':[{'tool':'github.fetch_pr','repository':'ntbaoheyhey/sc203-spambase-stability','pr':4,'attempts':2,'outcomes':['schema error; no request','Transport closed']},{'tool':'web_run','operation':'open','urls':['https://pytorch.org/docs/stable/notes/numerical_accuracy.html','https://huggingface.co/docs/transformers/model_doc/clap','https://arxiv.org/html/2311.05405v3'],'calls':2,'note':'First output was not emitted; repeated read. arXiv 404; do not cite.'},{'tool':'web_run','operation':'open','urls':['https://docs.pytorch.org/docs/2.8/notes/numerical_accuracy.html','https://arxiv.org/abs/2311.05405'],'note':'Second arXiv ID resolves to space physics: rejected as irrelevant; not counted.'}],'kaggle_commands':[],'gpu_commands':[]})
print(json.dumps({'output':str(out),'locks':'PASS','start':now.isoformat()}))
