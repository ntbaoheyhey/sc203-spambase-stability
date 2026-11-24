"""Metadata-only packaging for observed-cutoff diagnosis, not clean-room proof."""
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
        packed=(ROOT/(base+'payload.json.gz')).read_bytes()
        proof=json.loads((ROOT/(base+'payload-provenance.json')).read_text())
        assert hashlib.sha256(packed).hexdigest()==proof['compressed_sha256']
        raw=gzip.decompress(packed)
        assert hashlib.sha256(raw).hexdigest()==proof['payload_sha256']
        source='src/lanes/c3/fad_cutoff_diagnostic.py'
        code=(ROOT/source).read_text()+'\npayload_bytes=gzip.decompress(base64.b85decode('+repr(base64.b85encode(packed).decode())+'))\n'
        code+='assert hashlib.sha256(payload_bytes).hexdigest()=='+repr(proof['payload_sha256'])+'\n'
        code+='run_diagnostic(json.loads(payload_bytes))\n'
        make('c3-fad-cutoff-h1-'+mode+'-r1','vanthinhh',code,'c3-fad-cutoff',
            inputs=[base+'payload.json.gz',base+'payload-provenance.json'],
            source_files=[source,'scripts/lanes/c3/prepare_fad_cutoff.py'],priority=1)


if __name__=='__main__':main()
