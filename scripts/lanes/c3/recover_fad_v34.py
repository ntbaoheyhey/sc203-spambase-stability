"""Transfer only the saved numerical FAD draws between private C3 kernels."""
import base64
import hashlib
import sys
from pathlib import Path
import requests
from guard_c3 import guard
from kaggle_access import authenticate,output_pages
from kaggle_v34 import program,submit,collect

if __name__=='__main__':
    owner='vanthinhh'; name='sc203-c3-v34-fad-recovery-r1'
    if sys.argv[1]=='collect':
        collect(owner,name,{'fad_e2_reference.csv'},'fad')
    else:
        ref=owner+'/sc203-c3-v33-fad-functional-r1'
        guard(owner,ref)
        files=[f for p in output_pages(authenticate(owner),ref) for f in p.files
               if f.file_name=='c3-v33-fad-functional/bootstrap_draws.npz']
        assert len(files)==1
        remote=requests.get(files[0].url,timeout=45);remote.raise_for_status()
        blob=remote.content
        assert len(blob)<650000,'Use a private mounted checkpoint for larger numerical results'
        spec=dict(draws=base64.b64encode(blob).decode(),sha256=hashlib.sha256(blob).hexdigest())
        submit(owner,name,program(Path('src/lanes/c3/recover_fad_draws_v34.py'),spec,'fad'),timeout=900)
