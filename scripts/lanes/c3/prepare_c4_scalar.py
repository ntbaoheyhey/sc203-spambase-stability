"""Pin merged C4 fixture bytes; pack independent metric code for Kaggle."""
import base64
import gzip
import hashlib
import json
import subprocess
from pathlib import Path
from guard_c3 import ROOT,guard
from prepare_initial import make

C1='07ee6d87fb44b01ccc1d66aaf038aa7866607ef1'
C4='8c0027edf41313208c5c379edeabaf7f7b20fd73'


def main():
    guard();pins=set()
    def read(ref,expected=None,merged=True):
        raw=(ROOT/ref).read_bytes()
        if merged:assert raw==subprocess.check_output(['git','show',C1+':'+ref],cwd=ROOT),ref
        if expected:assert hashlib.sha256(raw).hexdigest()==expected,ref
        pins.add(ref);return raw
    audit=json.loads(read('outputs/lanes/c4/provenance/scalar_parity_audit.json'))
    fixtures=[];kernels=set()
    for index,summary in enumerate(audit['fixtures']):
        fixture=json.loads(read('outputs/lanes/c4/provenance/parity_source_'+str(index)+'.json'))
        assert fixture['source_id']==summary['source_id'] and fixture['official_split']=='train'
        result=json.loads(read(summary['result'],summary['result_sha256']))
        assert result['all_pass']
        scorer=json.loads(read(str(Path(summary['result']).with_name('scorer-result.json'))))
        scorer_hashes={p['path']:p['sha256'] for p in scorer['files']}
        rows=[]
        for pin in fixture['reference_files']:
            if '/rows/' not in pin['path']:continue
            raw=read(pin['path'],pin['sha256'])
            assert scorer_hashes['rows/'+Path(pin['path']).name]==pin['sha256']
            for line in raw.splitlines():
                row=json.loads(line)
                if not row['aligned']:rows.append(row)
        assert len(rows)==15 and {r['source_id'] for r in rows}=={fixture['source_id']}
        waves=fixture['entry']['arms']
        kernels.update(p['source_ref'] for p in waves.values())
        fixtures.append(dict(source_id=fixture['source_id'],waves=waves,rows=rows))
    author=json.loads(read('outputs/lanes/c3/provenance/c4_original_metric_sources/receipt.json',merged=False))
    wheels=json.loads(read('outputs/lanes/c3/provenance/c4_metric_wheels_cp313.json',merged=False))
    read('docs/lanes/c3/C4_AUDIT_CONTRACT.md',merged=False)
    read('docs/lanes/c3/C4_TRANSPORT_DIAGNOSIS.md',merged=False)
    read('outputs/lanes/c3/provenance/c4_original_metric_sources/extract_kl_ssim_mass.py.txt',author['sha256'],merged=False)
    payload=dict(c1_merged_pin=C1,c4_pin=C4,fixtures=fixtures,original_author_metric=author,scalar_wheels=wheels)
    raw=json.dumps(payload,separators=(',',':'),allow_nan=False).encode()
    sources=['src/lanes/c3/verify_waveforms.py','src/lanes/c3/verify_c4_scalar.py','scripts/lanes/c3/prepare_c4_scalar.py']
    code='\n'.join((ROOT/p).read_text() for p in sources[:2])+'\nimport base64,gzip\n'
    code+='payload_bytes=gzip.decompress(base64.b85decode('+repr(base64.b85encode(gzip.compress(raw,mtime=0)).decode())+'))\n'
    code+='assert hashlib.sha256(payload_bytes).hexdigest()=='+repr(hashlib.sha256(raw).hexdigest())+'\n'
    code+='run_c4_scalar(json.loads(payload_bytes))\n'
    name='c3-c4-mel-kl-r2'
    make(name,'vanthinhh',code,'c3-c4-scalar',inputs=sorted(pins),source_files=sources,internet=True,priority=3)
    folder=ROOT/'outputs/lanes/c3/jobs'/name
    metadata=json.loads((folder/'kernel-metadata.json').read_text());metadata['kernel_sources']=sorted(kernels)
    (folder/'kernel-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
    (folder/'payload.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    print(json.dumps(dict(job=name,input_pins=len(pins),source_ids=[f['source_id'] for f in fixtures],kernels=sorted(kernels))))


if __name__=='__main__':main()
