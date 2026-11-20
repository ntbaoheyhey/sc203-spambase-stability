"""Small committed packages for the current C3 campaign, with explicit scope."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from guard_c3 import ROOT, guard


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def package(name, account, files, spec, inputs, *, entrypoint, function='main', task='D.2',
            result_root, kernels=(), datasets=(), gpu=False, internet=False, bootstrap=False):
    guard(account, account + '/sc203-' + name)
    assert name.startswith('c3-v33-')
    assert task in {'D.1','D.2','D.3','D.4','D.5','D.6','D.7','D.8'}
    head = subprocess.check_output(['git','rev-parse','HEAD'], text=True).strip()
    paths = sorted(set(inputs) | set(files))
    for name_ in paths:
        path = Path(name_)
        assert not path.is_absolute() and '..' not in path.parts
        assert subprocess.check_output(['git','show',head+':'+name_]) == path.read_bytes(), 'Commit source first: '+name_
    for name_, source in files.items():
        assert Path(name_).read_text() == source
        if name_.endswith('.py'):
            ast.parse(source, filename=name_)
    spec = dict(spec, account=account, campaign='v33', task=task, code_commit=head,
                source_hashes={name_:sha(source.encode()) for name_,source in files.items()})
    payload = base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    source = ('import base64,hashlib,json,sys,zlib\nfrom pathlib import Path\n'
              'BLOB='+repr(payload)+'\n'
              'if __name__=="__main__":\n'
              '    data=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
              '    for name,source in data["files"].items():\n'
              '        path=Path(name);assert not path.is_absolute() and ".." not in path.parts\n'
              '        assert hashlib.sha256(source.encode()).hexdigest()==data["spec"]["source_hashes"][name]\n'
              '        path.parent.mkdir(parents=True,exist_ok=True);path.write_text(source)\n'
              '    sys.path.insert(0,str(Path.cwd()))\n'
              '    from '+entrypoint+' import '+function+'\n'
              '    '+function+'(data["spec"])\n')
    ast.parse(source)
    assert len(source.encode()) <= 1_000_000
    folder = ROOT / 'outputs/lanes/c3/jobs' / name
    folder.mkdir(parents=True, exist_ok=False)
    (folder/'run.py').write_text(source)
    ref = account+'/sc203-'+name
    meta = dict(id=ref,title='SC203 '+name,code_file='run.py',language='python',kernel_type='script',
                is_private=True,enable_gpu=gpu,enable_internet=internet,competition_sources=[],
                kernel_sources=list(kernels),dataset_sources=list(datasets))
    manifest = dict(job=name,account=account,kernel_ref=ref,status='PREPARED',campaign='v33',task=task,
        created_utc=datetime.now(timezone.utc).isoformat(),timeout_s=43200,private_verified=False,
        script_sha256=sha(source.encode()),clean_room_commit=head,bootstrap=bootstrap,priority=0,
        inputs=[dict(ref=p,sha256=sha(Path(p).read_bytes())) for p in paths],
        source_hashes={p:sha(Path(p).read_bytes()) for p in paths if p.startswith(('src/lanes/c3/','scripts/lanes/c3/'))},
        collect_roots=[result_root,'offline-bootstrap','runtime-lock.json'],result_path=result_root+'/result.json',
        collect_paths=[result_root+'/result.json',result_root+'/author_cli.log','runtime-lock.json','offline-bootstrap/result.json']+
            [result_root+'/items/'+r['row_id']+'/record.json' for r in spec.get('items',[])])
    for name_,value in [('kernel-metadata.json',meta),('manifest.json',manifest)]:
        (folder/name_).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(prepared=name,account=account,gpu=gpu,items=len(spec.get('items',[])),script_bytes=len(source))))
    return folder
