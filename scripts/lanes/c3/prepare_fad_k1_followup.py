"""Package newly collected K1 raw discrepancy for identical diagnostic methods."""
import base64
import gzip
import hashlib
import json
from guard_c3 import ROOT,guard
from prepare_initial import make


def main():
    guard();base='outputs/lanes/c3/jobs/c3-fad-k1-raw-r1/'
    packed=(ROOT/(base+'payload.json.gz')).read_bytes()
    proof=json.loads((ROOT/(base+'payload-provenance.json')).read_text())
    assert hashlib.sha256(packed).hexdigest()==proof['compressed_sha256']
    raw=gzip.decompress(packed);assert hashlib.sha256(raw).hexdigest()==proof['payload_sha256']
    result_path=base+'collected/c3-fad/result.json'
    result_raw=(ROOT/result_path).read_bytes();manifest=json.loads((ROOT/(base+'manifest.json')).read_text())
    assert manifest['status']=='COMPLETE' and manifest['private_verified']
    pin=next(x for x in manifest['outputs'] if x['path']==result_path)
    assert hashlib.sha256(result_raw).hexdigest()==pin['sha256']
    for kind,source,entry in [('third','src/lanes/c3/fad_third.py','run_third'),
                              ('cutoff','src/lanes/c3/fad_cutoff_diagnostic.py','run_diagnostic')]:
        payload=json.loads(raw);payload.update(c3_result=json.loads(result_raw),c3_result_sha256=pin['sha256'])
        encoded=json.dumps(payload,separators=(',',':'),allow_nan=False).encode()
        data=gzip.compress(encoded,mtime=0)
        code=(ROOT/source).read_text()+'\npayload_bytes=gzip.decompress(base64.b85decode('+repr(base64.b85encode(data).decode())+'))\n'
        code+='assert hashlib.sha256(payload_bytes).hexdigest()=='+repr(hashlib.sha256(encoded).hexdigest())+'\n'
        code+=entry+'(json.loads(payload_bytes))\n'
        make('c3-fad-'+kind+'-k1-raw-r1','vanthinhh',code,'c3-fad-'+kind,
            inputs=[base+'payload.json.gz',base+'payload-provenance.json',result_path],
            source_files=[source,'scripts/lanes/c3/prepare_fad_k1_followup.py'],priority=0 if kind=='third' else 1)


if __name__=='__main__':main()
