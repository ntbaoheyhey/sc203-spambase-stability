"""Inspect exact in-scope production sources and prepare private header scans."""
import argparse
import ast
import base64
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import zlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'v24'))
from kaggle_access import authenticate

REFS={
 'aajayagh':['sonicmaster-7000-recovery-s02','sonicmaster-7000-auto-s05','sonicmaster-7000-auto-s10','sonicmaster-7000-auto-s15'],
 'lquangnhtt':['sonicmaster-7000-auto-s04','sonicmaster-7000-recover-s07','sonicmaster-7000-auto-s09','sonicmaster-7000-auto-s14'],
 'mnhcutephoomaique':['sonicmaster-7000-auto-s03','sonicmaster-7000-auto-s08','sonicmaster-7000-recover-s12','sonicmaster-7000-auto-s13'],
 'tietietie':['sonicmaster-7000-auto-s01','sonicmaster-7000-auto-s06','sonicmaster-7000-auto-s11','sonicmaster-7000-auto-s16']}


def main(account,attempt=1):
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    api=authenticate(account);sources=[]
    folder=Path('outputs/v25/jobs')/(f'k0-headers-{account}-r{attempt}');folder.mkdir(exist_ok=True)
    if (folder/'manifest.json').exists():assert json.loads((folder/'manifest.json').read_text())['status']=='PREPARED'
    inspected=Path('outputs/v25/provenance/k0/production')/account;inspected.mkdir(parents=True,exist_ok=True)
    if attempt>1:
        sources=json.loads((inspected/'sources.json').read_text())
        assert {s['ref'] for s in sources}=={account+'/'+slug for slug in REFS[account]}
        for s in sources:
            path=inspected/(s['ref'].split('/')[1]+'.py')
            assert hashlib.sha256(path.read_bytes()).hexdigest()==s['inspected_code_sha256']
    for slug in (REFS[account] if attempt==1 else []):
        request=ApiGetKernelRequest();request.user_name=account;request.kernel_slug=slug
        with api.build_kaggle_client() as client:remote=client.kernels.kernels_api_client.get_kernel(request)
        source=remote.blob.source;tree=ast.parse(source)
        assignments=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='RUN' for t in n.targets)]
        assert len(assignments)==1
        node=assignments[0];run=ast.literal_eval(node.value)
        assert all(c['split']=='test' for c in run['cases'])
        assert len({c['sample_id'] for c in run['cases']})==len(run['cases'])
        source_hash=hashlib.sha256(source.encode()).hexdigest()
        # Keep exact executable code, replace the huge repeated data literal by a pointer.
        lines=source.splitlines(keepends=True)
        compact=''.join(lines[:node.lineno-1])+f'# RUN literal omitted; original SHA256 {source_hash}; config in sources.json.\n'+''.join(lines[node.end_lineno:])
        assert not re.search(r'(?:KGAT_|hf_|ghp_|github_pat_)[A-Za-z0-9_\-]{20,}',compact)
        (inspected/(slug+'.py')).write_text(compact)
        sources.append(dict(ref=account+'/'+slug,shard=run['shard'],plan_sha256=run['plan_sha256'],
            config=run['config'],item_ids=[c['sample_id'] for c in run['cases']],
            source_sha256=source_hash,inspected_code_sha256=hashlib.sha256(compact.encode()).hexdigest(),
            private=remote.metadata.is_private))
    (inspected/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    worker=Path('scripts/v25/k0_headers_worker.py').read_text();ast.parse(worker)
    spec=dict(account=account,sources=sources)
    blob=base64.b64encode(zlib.compress(json.dumps(dict(worker=worker,spec=spec)).encode())).decode()
    code='''import base64,json,sys,zlib
from pathlib import Path
BLOB="__BLOB__"
if __name__=='__main__':
    sys.path.insert(0,str(Path.cwd()))
    bundle=json.loads(zlib.decompress(base64.b64decode(BLOB)))
    Path('k0_headers_worker.py').write_text(bundle['worker'])
    from k0_headers_worker import main
    main(bundle['spec'])
'''.replace('__BLOB__',blob)
    (folder/'run.py').write_text(code)
    ref=f'{account}/sc203-v25-k0-headers-{account}-r{attempt}'
    metadata=dict(id=ref,title=f'SC203 v25 K0 headers {account} r{attempt}',code_file='run.py',language='python',kernel_type='script',
                  is_private=True,enable_gpu=False,enable_internet=False,dataset_sources=[],kernel_sources=[s['ref'] for s in sources])
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    manifest=dict(account=account,kernel_ref=ref,code_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
        inputs=[dict(ref=s['ref'],sha256=s['source_sha256']) for s in sources],
        source_hashes={'k0_headers_worker.py':hashlib.sha256(worker.encode()).hexdigest()},
        script_sha256=hashlib.sha256(code.encode()).hexdigest(),outputs=[],start_utc=None,end_utc=None,gpu_hours=0,cpu_hours=0,
        status='PREPARED',failure_cause=None,timeout_s=3600,attempt=attempt,created_utc=datetime.now(timezone.utc).isoformat(),
        result_path='k0-headers/result.json',collect_roots=['k0-headers'])
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(account=account,n_items=sum(len(s['item_ids']) for s in sources),n_kernels=len(sources))),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('account',choices=list(REFS))
    parser.add_argument('--attempt',type=int,choices=[1,2,3],default=1)
    args=parser.parse_args();main(args.account,args.attempt)
