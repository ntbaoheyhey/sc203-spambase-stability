"""Metadata-only packaging of remaining hash-bound TRAIN FAD scopes."""
import ast
import base64
import gzip
import hashlib
import json
import struct
from pathlib import Path
from guard_c3 import ROOT, guard
from prepare_initial import make
from prepare_primary import PINS, read, result


def build(study, label, mode, account):
    PINS.clear()
    job = ('v30-h1-aggregate-r1' if study == 'h1' else
           'v30-h2-length-aggregate-r1' if study == 'h2q' else 'v30-h3-'+label+'-aggregate-r1')
    target, manifest = result(job)
    ids = target['source_ids']
    if study == 'h1':
        arms = ['C','S_on', 'P5' if label == 'nominal-pr5' else 'S_off']
        name = 'S_on_minus_'+arms[-1]
        expected = {name:target['fad'][mode][name]}
    else:
        arms = ['C','S_on','S_off']
        name = 'S_on_minus_S_off'
        expected = {name:target['fad'][label][mode]}
    rows = {a:{} for a in arms}
    identity = []
    for pin in manifest['inputs']:
        if '-score/result.json' not in pin['ref']:
            continue
        score = json.loads(read(pin['ref'],pin['sha256']))
        if study == 'h2q' and score['length_label'] != label:
            continue
        assert score['official_split'] == 'train' and not score['fresh_test_accessed']
        assert score['evaluator_binding'] == target['evaluator_binding']
        folder = Path(pin['ref']).parent
        for item in score['files']:
            path = item['path']
            if not path.startswith('embeddings/') or path.rsplit('-',1)[-1] not in {a+'.jsonl' for a in arms}:
                continue
            selected = [r for line in read(str(folder/path),item['sha256']).splitlines()
                        if (r:=json.loads(line))['region'] == 'whole' and r['aligned'] == (mode == 'aligned')]
            assert len(selected) == 1
            row = selected[0]
            arm, sid = row['arm'], row['source_id']
            assert sid in ids and sid not in rows[arm] and len(row['embedding']) == 512
            rows[arm][sid] = row['embedding']
            identity.append({k:v for k,v in row.items() if k != 'embedding'})
    arrays = {}
    for arm in arms:
        assert set(rows[arm]) == set(ids)
        flat = [v for sid in ids for v in rows[arm][sid]]
        raw = struct.pack('<'+'d'*len(flat),*flat)
        assert list(struct.unpack('<'+'d'*len(flat),raw)) == flat
        arrays[arm] = dict(dtype='<f8',shape=[len(ids),512],sha256=hashlib.sha256(raw).hexdigest(),
                           gzip_b85=base64.b85encode(gzip.compress(raw,mtime=0)).decode())
    identity_raw = json.dumps(dict(identity=identity,arrays={a:v['sha256'] for a,v in arrays.items()}),sort_keys=True).encode()
    payload = dict(study=study,label=label,mode=mode,arrays=arrays,source_ids=ids,
                   contrasts={name:arms[1:]},expected=expected,seed=target['seed'],
                   indices_sha256=target['indices_sha256'],structural_alias=study == 'h2q' and label in ['10','20'],
                   source_payload_sha256=hashlib.sha256(identity_raw).hexdigest())
    for ref in ['docs/lanes/c3/CLEAN_ROOM.md','docs/lanes/c3/FAD_EXTENSION_CONTRACT.md',
                'docs/v30/prereg/'+('H2' if study == 'h2q' else study.upper())+'.md']:
        read(ref)
    refs = ['src/lanes/c3/independent_fad.py','src/lanes/c3/independent_fad_extended.py']
    raw = json.dumps(payload,separators=(',',':'),allow_nan=False).encode()
    packed = gzip.compress(raw,mtime=0)
    code = '\n'.join((ROOT/ref).read_text() for ref in refs)+'\n'
    code += 'payload_bytes=gzip.decompress(base64.b85decode('+repr(base64.b85encode(packed).decode())+'))\n'
    code += 'assert hashlib.sha256(payload_bytes).hexdigest()=='+repr(hashlib.sha256(raw).hexdigest())+'\n'
    code += 'run_fad_extended(json.loads(payload_bytes))\n'
    ast.parse(code)
    jobname = 'c3-fad-ext-'+study+'-'+label.replace('.','p')+'-'+mode+'-r1'
    folder = ROOT/'outputs/lanes/c3/jobs'/jobname
    assert not folder.exists(), 'Never replace an existing attempt'
    make(jobname,account,code,'c3-fad',inputs=sorted(PINS),
         source_files=refs+['scripts/lanes/c3/prepare_fad_extended.py'],priority=6)
    (folder/'payload.json.gz').write_bytes(packed)
    (folder/'payload-provenance.json').write_text(json.dumps(dict(input_files=len(PINS),embedding_identity=identity,
        source_payload_sha256=payload['source_payload_sha256'],payload_sha256=hashlib.sha256(raw).hexdigest(),
        compressed_sha256=hashlib.sha256(packed).hexdigest(),science_executed_locally=False,
        estimator='Previously pushed C3 formula unchanged; expanded prereg scope and sample size',
        transport='Lossless float64 roundtrip'),indent=2)+'\n')


def main():
    accounts = guard()['leases']['C3']
    specs = [('h1',x) for x in ['nominal-pr5','nominal-baseline']]
    specs += [('h2q',x) for x in ['10','20','20.1','25','29.9','30']]
    specs += [('h3',x) for x in ['audiosr','resemble']]
    for i,(study,label) in enumerate(specs):
        for j,mode in enumerate(['raw','aligned']):
            build(study,label,mode,accounts[(i*2+j)%len(accounts)])


if __name__ == '__main__':
    main()
