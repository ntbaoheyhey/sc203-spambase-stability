"""Package existing fixed C4 fixture payload and independent C3 metric setup."""
import base64
import gzip
import hashlib
import json
from guard_c3 import ROOT,guard
from prepare_initial import make


def main():
    guard()
    scalar='outputs/lanes/c3/jobs/c3-c4-mel-kl-r2/'
    waveform='outputs/lanes/c3/jobs/c3-waveforms-raw-r4/'
    payload=json.loads(gzip.decompress((ROOT/scalar/'payload.json.gz').read_bytes()))
    model=json.loads(gzip.decompress((ROOT/waveform/'payload.json.gz').read_bytes()))
    for key in ['visqol','checkpoint','wheels']:payload[key]=model[key]
    raw=json.dumps(payload,separators=(',',':'),allow_nan=False).encode()
    sources=['src/lanes/c3/verify_waveforms.py','src/lanes/c3/verify_c4_scalar.py',
             'src/lanes/c3/verify_c4_pq_visqol.py','scripts/lanes/c3/prepare_c4_pq_visqol.py']
    code='\n'.join((ROOT/p).read_text() for p in sources[:3])
    code+='\nimport base64,gzip\npayload_bytes=gzip.decompress(base64.b85decode('+repr(base64.b85encode(gzip.compress(raw,mtime=0)).decode())+'))\n'
    code+='assert hashlib.sha256(payload_bytes).hexdigest()=='+repr(hashlib.sha256(raw).hexdigest())+'\nrun_c4_pq_visqol(json.loads(payload_bytes))\n'
    name='c3-c4-pq-visqol-r2'
    make(name,'vanthinhh',code,'c3-c4-pq-visqol',priority=3,internet=True,source_files=sources,
        inputs=[scalar+'payload.json.gz',waveform+'payload.json.gz','docs/lanes/c3/C4_PQ_VISQOL_CONTRACT.md',
                'outputs/lanes/c3/provenance/c4_remote_rows.json','outputs/lanes/c3/provenance/c4_scalar_verified.json',
                'outputs/lanes/c3/provenance/v3_input_access.json','docs/lanes/c3/V3_BUILD_REPAIR.md'])
    folder=ROOT/'outputs/lanes/c3/jobs'/name
    metadata=json.loads((folder/'kernel-metadata.json').read_text())
    metadata['kernel_sources']=json.loads((ROOT/scalar/'kernel-metadata.json').read_text())['kernel_sources']
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    (folder/'payload.json.gz').write_bytes(gzip.compress(raw,mtime=0))


if __name__=='__main__':main()
