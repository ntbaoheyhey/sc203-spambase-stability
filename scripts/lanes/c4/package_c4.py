"""Small committed private packages; metadata-only preparation on the Mac."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import zlib
from guards import c4_guard, check_local, science_allowed, ROOT


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def unpack(path):
    for node in ast.walk(ast.parse(Path(path).read_text())):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and len(node.value)>1000:
            try:
                data=json.loads(zlib.decompress(base64.b64decode(node.value)))
            except (ValueError,zlib.error):
                continue
            if isinstance(data,dict) and 'files' in data and 'spec' in data:
                return data
    raise ValueError('No pinned package payload')


def build_source(files, spec, entrypoint):
    blob=base64.b64encode(zlib.compress(json.dumps(dict(files=files,spec=spec)).encode(),9)).decode()
    code=('import base64,hashlib,json,sys,zlib\nfrom pathlib import Path\nBLOB='+repr(blob)+'\n'
          'if __name__=="__main__":\n'
          '    b=json.loads(zlib.decompress(base64.b64decode(BLOB)))\n'
          '    for n,s in b["files"].items():\n'
          '        p=Path(n);assert not p.is_absolute() and ".." not in p.parts\n'
          '        assert hashlib.sha256(s.encode()).hexdigest()==b["spec"]["source_hashes"][n]\n'
          '        p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)\n'
          '    sys.path[:0]=[str(Path.cwd()/"scripts/lanes/c4"),str(Path.cwd())]\n'
          '    from '+entrypoint+' import main\n    main(b["spec"])\n')
    ast.parse(code)
    return code


def package(name, account, files, spec, inputs, *, phase, result_root,
            entrypoint, kernels=(), datasets=(), gpu=False, internet=False, authority=None):
    check_local(ROOT)
    assert name.startswith('c4-') and '/' not in name
    ref=account+'/sc203-'+name
    lease=c4_guard(account,ref)
    paths=list(dict.fromkeys([Path(p) for p in inputs]))
    for path in paths:
        assert not path.is_absolute() and '..' not in path.parts
        assert subprocess.check_output(['git','show','HEAD:'+str(path)])==path.read_bytes(), str(path)
    for name_,source in files.items():
        path=Path(name_)
        assert not path.is_absolute() and '..' not in path.parts
        if path.suffix=='.py':ast.parse(source,filename=name_)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    spec=dict(spec,job=name,account=account,kernel_ref=ref,code_commit=commit,
              source_hashes={n:hashlib.sha256(s.encode()).hexdigest() for n,s in files.items()})
    code=build_source(files,spec,entrypoint)
    folder=Path('outputs/lanes/c4/jobs')/name
    folder.mkdir(parents=True,exist_ok=False)
    (folder/'run.py').write_text(code)
    meta=dict(id=ref,title='SC203 '+name,code_file='run.py',language='python',kernel_type='script',
              is_private=True,enable_gpu=gpu,enable_internet=internet,
              dataset_sources=list(datasets),kernel_sources=list(kernels))
    manifest=dict(account=account,kernel_ref=ref,code_commit=commit,account_lease_version=lease['version'],
        inputs=[dict(ref=str(p),sha256=sha(p)) for p in paths],source_hashes=spec['source_hashes'],
        script_sha256=sha(folder/'run.py'),outputs=[],start_utc=None,end_utc=None,status='PREPARED',
        failure_cause=None,timeout_s=43200,attempt=1,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path=result_root+'/result.json',collect_roots=[result_root,'runtime-lock.json'],
        study='C4',authority=dict(authority) if authority is not None else
            dict(phase=phase,official_split='train'),new_test_compute=False)
    if phase == 'v33-dev-fit':
        manifest['v33_input_manifest'] = spec['input_manifest']
    if phase == 'v33-pool-train':
        manifest['training_contract'] = spec['training_contract']
        manifest['timeout_s'] = spec['training_contract']['server_timeout_s']
    assert manifest['authority']['phase'] == phase
    science_allowed(manifest)
    for name_,value in [('kernel-metadata.json',meta),('manifest.json',manifest)]:
        (folder/name_).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(dict(job=name,kernel_ref=ref,script_bytes=len(code),submitted=False)))
    return folder
