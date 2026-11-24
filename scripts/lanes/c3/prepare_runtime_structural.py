"""Pack original execution records, with no local numerical analysis."""
import ast
import base64
import gzip
import hashlib
import json
from pathlib import Path
from guard_c3 import ROOT,guard
from prepare_initial import make
from prepare_primary import PINS,read,result


def main():
    guard()
    PINS.clear()
    blocks = []
    target,manifest = result('v30-h2-length-aggregate-r1')
    rows = []
    original = {}
    for pin in manifest['inputs']:
        if 'infer' not in pin['ref'] or not pin['ref'].endswith('/result.json'):
            continue
        data = json.loads(read(pin['ref'],pin['sha256']))
        if '/v26-k1plus-inference-pilot-r1/' in pin['ref']:
            original = {r['source_id']:r for r in data['rows']}
        else:
            assert data['official_split'] == 'train' and data['test_accessed'] is False
            rows.extend(data['rows'])
    assert len(rows) == len({r['source_id'] for r in rows}) == 16
    for label in ['10','20','20.1','25','29.9','30']:
        blocks.append(dict(study='h2q',label=label,source_ids=target['source_ids'],
            indices_sha256=target['indices_sha256'],runtime=target['runtime'][label],
            rows=[dict(source_id=r['source_id'],**r['lengths'][label]) for r in rows],
            reused_original=original if label == '30' else {},hardware=target['runtime_hardware']))
    for model in ['audiosr','resemble','apollo']:
        target,manifest = result('v30-h3-'+model+'-aggregate-r1')
        pin = next(p for p in manifest['inputs'] if 'infer' in p['ref'] and p['ref'].endswith('/result.json'))
        data = json.loads(read(pin['ref'],pin['sha256']))
        assert data['official_split'] == 'train' and data['test_accessed'] is False
        blocks.append(dict(study='h3',label=model,source_ids=target['source_ids'],
            indices_sha256=target['indices_sha256'],runtime=target['runtime'][model],
            rows=data['rows'],hardware=data['hardware']))
    for ref in ['docs/v30/prereg/H2.md','docs/v30/prereg/H3.md','docs/lanes/c3/RUNTIME_STRUCTURAL_CONTRACT.md',
                'docs/lanes/c3/CLEAN_ROOM.md']:
        read(ref)
    raw = json.dumps(dict(blocks=blocks),separators=(',',':'),allow_nan=False).encode()
    packed = gzip.compress(raw,mtime=0)
    refs = ['src/lanes/c3/independent_stats.py','src/lanes/c3/verify_runtime_structural.py']
    code = '\n'.join((ROOT/p).read_text() for p in refs)+'\nimport base64,gzip\n'
    code += 'payload_bytes=gzip.decompress(base64.b85decode('+repr(base64.b85encode(packed).decode())+'))\n'
    code += 'assert hashlib.sha256(payload_bytes).hexdigest()=='+repr(hashlib.sha256(raw).hexdigest())+'\n'
    code += 'run_runtime_structural(json.loads(payload_bytes))\n'
    ast.parse(code)
    make('c3-runtime-structural-r1','vanthinhh',code,'c3-runtime-structural',inputs=sorted(PINS),
         source_files=refs+['scripts/lanes/c3/prepare_runtime_structural.py'],priority=4)
    (ROOT/'outputs/lanes/c3/jobs/c3-runtime-structural-r1/payload.json.gz').write_bytes(packed)


if __name__ == '__main__':
    main()
