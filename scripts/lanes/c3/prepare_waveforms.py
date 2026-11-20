"""Package frozen sample metadata; waveform/model processing stays on Kaggle."""
import base64
import gzip
import hashlib
import json
from pathlib import Path
from guard_c3 import ROOT,guard
from prepare_primary import PINS,read,result
from prepare_initial import make


def main():
    guard();PINS.clear()
    sample_ref='outputs/lanes/c3/jobs/c3-v3-sample-r1/collected/c3-v3-sample/result.json'
    sample_raw=read(sample_ref);sample=json.loads(sample_raw);ids=sample['source_ids']
    assert len(ids)==len(set(ids))==8
    _,aggregate=result('v26-k1plus-owner-aggregate-r1')
    items={sid:dict(source_id=sid,waves={},expected={}) for sid in ids};kernels=set()
    for pin in aggregate['inputs']:
        if '/k1plus-inference/result.json' not in pin['ref']:continue
        inference=json.loads(read(pin['ref'],pin['sha256']))
        selected=[row for row in inference['rows'] if row['source_id'] in items]
        if not selected:continue
        folder=Path(pin['ref']).parents[2]
        manifest=json.loads(read(str(folder/'manifest.json')))
        kernels.add(manifest['kernel_ref'])
        stage_pin=next(p for p in manifest['inputs'] if '/fresh-stage/result.json' in p['ref'])
        staging=json.loads(read(stage_pin['ref'],stage_pin['sha256']))
        stage_manifest=json.loads(read(str(Path(stage_pin['ref']).parents[2]/'manifest.json')))
        kernels.add(stage_manifest['kernel_ref'])
        stage={r['source_id']:r for r in staging['rows']}
        for row in selected:
            item=items[row['source_id']];item['item_id']=row['item_id']
            assert stage[row['source_id']]['official_split']=='train'
            for arm in ['S_on','S_off']:
                item['waves'][arm]=dict(kernel_ref=manifest['kernel_ref'],
                    path='k1plus-inference/'+row['arms'][arm]['file'],sha256=row['arms'][arm]['sha256'])
            clean=stage[row['source_id']]
            item['waves']['C']=dict(kernel_ref=stage_manifest['kernel_ref'],
                path='fresh-stage/'+clean['C_file'],sha256=clean['C_sha256'])
    for pin in aggregate['inputs']:
        if '/paired-score/result.json' not in pin['ref']:continue
        score=json.loads(read(pin['ref'],pin['sha256']))
        if not set(score['source_ids'])&set(ids):continue
        for entry in score['files']:
            if not entry['path'].startswith('rows/'):continue
            path=Path(pin['ref']).parent/entry['path']
            for line in read(str(path),entry['sha256']).splitlines():
                row=json.loads(line)
                if row['source_id'] not in items or row['arm'] not in ['S_on','S_off'] or row['aligned'] or row['region'] not in ['whole','tail']:continue
                target=items[row['source_id']]['expected'].setdefault(row['arm'],{})
                assert row['region'] not in target
                assert row['stop']==1320960 and row['start']==(0 if row['region']=='whole' else 882000)
                target[row['region']]={k:row[k] for k in ['pq','visqol']}
    for item in items.values():
        assert set(item['waves'])=={'C','S_on','S_off'}
        assert all(set(item['expected'][arm])=={'whole','tail'} for arm in ['S_on','S_off'])
    spec=json.loads(read('outputs/v25/provenance/pinned_scorer/spec.json'))
    wheels=json.loads(read('outputs/v25/provenance/pinned_scorer/wheels-expected.json'))
    payload=dict(source_ids=ids,sample_sha256=hashlib.sha256(sample_raw).hexdigest(),
        items=[items[sid] for sid in ids],visqol=spec['visqol'],
        checkpoint=next(p for p in spec['metric_pins'] if p['repo']=='facebook/audiobox-aesthetics'),
        wheels=[p for p in wheels['files'] if p['package'] in ['audiobox-aesthetics','submitit','huggingface-hub']])
    read('outputs/lanes/c3/provenance/v3_input_access.json')
    read('docs/lanes/c3/V3_SELECTION.md');read('docs/lanes/c3/V3_CONTRACT.md')
    read('docs/lanes/c3/V3_BUILD_REPAIR.md')
    raw=json.dumps(payload,separators=(',',':'),allow_nan=False).encode()
    code=(ROOT/'src/lanes/c3/verify_waveforms.py').read_text()+'\nimport base64,gzip\n'
    code+='payload_bytes=gzip.decompress(base64.b85decode('+repr(base64.b85encode(gzip.compress(raw,mtime=0)).decode())+'))\n'
    code+='assert hashlib.sha256(payload_bytes).hexdigest()=='+repr(hashlib.sha256(raw).hexdigest())+'\n'
    code+='run_waveforms(json.loads(payload_bytes))\n'
    name='c3-waveforms-raw-r4'
    make(name,'vanthinhh',code,'c3-waveforms',inputs=sorted(PINS),
        source_files=['src/lanes/c3/verify_waveforms.py','scripts/lanes/c3/prepare_waveforms.py'],internet=True,priority=2)
    folder=ROOT/'outputs/lanes/c3/jobs'/name
    meta=json.loads((folder/'kernel-metadata.json').read_text());meta['kernel_sources']=sorted(kernels)
    (folder/'kernel-metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
    (folder/'payload.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    print(json.dumps(dict(source_ids=ids,kernels=sorted(kernels),input_pins=len(PINS),script_bytes=len(code.encode()))))


if __name__=='__main__':main()
