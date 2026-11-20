"""Repackage byte-pinned arrays for the minimal third Kaggle calculation."""
import ast
import base64
import gzip
import hashlib
import json
from guard_c3 import ROOT,guard
from prepare_initial import make


def main():
    guard()
    for mode in ['raw','aligned']:
        base='outputs/lanes/c3/jobs/c3-fad-h1-'+mode+'-r1/'
        compressed=(ROOT/(base+'payload.json.gz')).read_bytes()
        proof=json.loads((ROOT/(base+'payload-provenance.json')).read_text())
        assert hashlib.sha256(compressed).hexdigest()==proof['compressed_sha256']
        raw=gzip.decompress(compressed)
        assert hashlib.sha256(raw).hexdigest()==proof['payload_sha256']
        payload=json.loads(raw)
        result_path=base+'collected/c3-fad/result.json'
        result_raw=(ROOT/result_path).read_bytes()
        manifest=json.loads((ROOT/(base+'manifest.json')).read_text())
        assert manifest['status']=='COMPLETE' and manifest['private_verified']
        pin=next(x for x in manifest['outputs'] if x['path']==result_path)
        assert hashlib.sha256(result_raw).hexdigest()==pin['sha256']
        payload.update(c3_result=json.loads(result_raw),c3_result_sha256=pin['sha256'])
        packed=gzip.compress(json.dumps(payload,separators=(',',':'),allow_nan=False).encode(),mtime=0)
        source='src/lanes/c3/fad_third.py'
        code=(ROOT/source).read_text()+'\npayload_bytes=gzip.decompress(base64.b85decode('+repr(base64.b85encode(packed).decode())+'))\n'
        code+='assert hashlib.sha256(payload_bytes).hexdigest()=='+repr(hashlib.sha256(gzip.decompress(packed)).hexdigest())+'\n'
        code+='run_third(json.loads(payload_bytes))\n';ast.parse(code)
        make('c3-fad-third-h1-'+mode+'-r1','vanthinhh',code,'c3-fad-third',
            inputs=[base+'payload.json.gz',base+'payload-provenance.json',result_path],
            source_files=[source,'scripts/lanes/c3/prepare_fad_third.py'],priority=0)


if __name__=='__main__':main()
