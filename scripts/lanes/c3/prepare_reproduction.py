"""Pack unchanged H5 source/receipt; Mac performs only metadata/hash packaging."""
import base64
import gzip
import hashlib
import json
import subprocess
from guard_c3 import ROOT,guard
from prepare_initial import make,WHEELS


def main():
    guard()
    base='outputs/v25/jobs/v30-h5-holm-r1/'
    m=json.loads((ROOT/base/'manifest.json').read_text())
    code=(ROOT/base/'run.py').read_bytes()
    assert hashlib.sha256(code).hexdigest()==m['script_sha256']
    assert code==subprocess.check_output(['git','show',m['submission_commit']+':'+base+'run.py'],cwd=ROOT)
    result_path=base+'collected/'+m['result_path']
    raw=(ROOT/result_path).read_bytes()
    result_pin=next(p for p in m['outputs'] if p['path']==result_path)
    assert hashlib.sha256(raw).hexdigest()==result_pin['sha256']
    payload=dict(original_source=code.decode(),script_sha256=m['script_sha256'],
        original_source_commit=m['submission_commit'],expected_result=json.loads(raw),
        receipt_text=(ROOT/'docs/lanes/c3/V7_RECEIPT.md').read_text(),
        independent_h5_receipt='outputs/lanes/c3/provenance/primary_verified.json')
    raw=json.dumps(payload,separators=(',',':'),allow_nan=False).encode()
    worker=(ROOT/'src/lanes/c3/reproduce_h5.py').read_text()
    worker+='\nimport base64,gzip\npayload_bytes=gzip.decompress(base64.b85decode('+repr(base64.b85encode(gzip.compress(raw,mtime=0)).decode())+'))\n'
    worker+='assert hashlib.sha256(payload_bytes).hexdigest()=='+repr(hashlib.sha256(raw).hexdigest())+'\nrun_reproduction(json.loads(payload_bytes))\n'
    name='c3-reproduce-h5-r1'
    make(name,'vanthinhh',worker,'c3-reproduction',priority=4,datasets=[WHEELS],
        inputs=[base+'manifest.json',base+'run.py',result_path,'docs/lanes/c3/V7_RECEIPT.md',
                'outputs/lanes/c3/provenance/primary_verified.json'],
        source_files=['src/lanes/c3/reproduce_h5.py','scripts/lanes/c3/prepare_reproduction.py'])
    (ROOT/'outputs/lanes/c3/jobs'/name/'payload.json.gz').write_bytes(gzip.compress(raw,mtime=0))


if __name__=='__main__':main()
