"""Metadata/hash-only C* completeness audit; no statistics or metric calls."""
import hashlib
import json
from pathlib import Path
from collections import Counter

OUT=Path('outputs/v16_20261108T162135Z')
LOCAL=OUT/'local-only/b1-selected-test'

def read(p):return json.loads(Path(p).read_text())
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for block in iter(lambda:f.read(8*1024*1024),b''):h.update(block)
    return h.hexdigest()
def pin(p):return dict(path=str(p),sha256=sha(p))
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def audit():
    checked={}
    def verify(p):
        if p['path'] not in checked:checked[p['path']]=sha(p['path'])
        if checked[p['path']]!=p['sha256']:raise RuntimeError('Audit hash mismatch: '+p['path'])
    frozen=read('FROZEN_SELECTION_v18.json')
    binding=read(OUT/'b1-selected-test/binding.json')
    renderer=read(LOCAL/'renders/binding.json')
    runtime=read(LOCAL/'scores/binding.json')
    rows=renderer['manifest'];by_id={r['sample_id']:r for r in rows}
    assert len(rows)==len(by_id)==1400 and len({r['source_id'] for r in rows})==200
    assert digest(rows)==binding['test_manifest_sha256']
    verify(binding['freeze']);verify(binding['canonical'])
    for p in binding['implementations']:verify(p)
    for p,h in runtime['sources'].items():verify(dict(path=p,sha256=h))
    collection=read(OUT/'b1-selected-test/collection.json')
    assert collection['samples']==1400 and collection['manifest_sha256']==digest(rows)
    assert len(collection['results'])==len({p['path'] for p in collection['results']})==1400
    seals=list((LOCAL/'samples').glob('*-complete.json'))
    assert len(seals)==1400 and len(list((LOCAL/'samples').glob('*.json')))==2800
    source_counts=Counter();sample_ids=set();metric_refs=set();render_ids=set();family_counts=Counter()
    for seal in seals:
        saved=read(seal)['result'];verify(saved)
        sample=read(saved['path']);sid=sample['sample_id']
        assert sid not in sample_ids and sid in by_id;sample_ids.add(sid)
        row=by_id[sid];source_counts[row['source_id']]+=1
        assert sample['sample_sha256']==digest(row) and sample['freeze']==binding['freeze']
        assert sample['source_id']==row['source_id'] and len(sample['evidence'])==4
        scalar,extra,vector,render_pin=sample['evidence']
        for p in sample['evidence']:verify(p)
        render=read(render_pin['path']);render_ids.add(render_pin['path'])
        assert render['specification']==dict(freeze=binding['freeze'],inputs={k:row['audio'][k]['sha256'] for k in ('input','vae','sonicmaster')},sample_id=sid,attributes=row['attributes'])
        for key in ('audio','floats','clean'):verify(render[key])
        verify(read(render['floats']['path'])['archive'])
        for kind,p in zip(('scalar_pq','supplementary','embedding'),(scalar,extra,vector)):
            result=read(p['path']);req=result['request'];parent=Path(p['path']).parent
            expected=dict(kind=kind,audio_sha256=render['audio']['sha256'],
                clean_sha256=render['clean']['sha256'] if kind!='embedding' else None,
                attributes=row['attributes'] if kind=='scalar_pq' else [],runtime_sha256=digest(runtime))
            assert req==expected and parent.name==digest(req)
            assert read(parent/'intent.json')['request']==req
            assert read(parent/'complete.json')==dict(result_sha256=p['sha256'])
            assert p['path'] not in metric_refs
            metric_refs.add(p['path']);family_counts[kind]+=1
    assert sample_ids==set(by_id) and len(source_counts)==200 and set(source_counts.values())=={7}
    assert len(render_ids)==1400
    for p in collection['results']:verify(p)
    assert {p['path'] for p in collection['results']}=={read(s)['result']['path'] for s in seals}
    intents=list((LOCAL/'scores').glob('*/*/intent.json'))
    results=list((LOCAL/'scores').glob('*/*/result.json'))
    completes=list((LOCAL/'scores').glob('*/*/complete.json'))
    assert len(intents)==len(results)==len(completes)
    request_ids=set()
    for intent in intents:
        req=read(intent)['request'];key=digest(req)
        assert key not in request_ids and intent.parent.name==key;request_ids.add(key)
        result=intent.parent/'result.json';complete=intent.parent/'complete.json'
        assert read(result)['request']==req
        assert read(complete)==dict(result_sha256=sha(result))
        assert str(result) in metric_refs
    assert {str(p) for p in results}==metric_refs
    assert family_counts==dict(scalar_pq=1400,supplementary=1400,embedding=1400)
    checkpoint=read(OUT/'v19/user-stop/result.json')
    for key in ('evidence_index','scoring_result','inner_result'):verify(checkpoint[key])
    old=read(checkpoint['evidence_index']['path'])
    for entry in old['samples']:
        verify(entry['result']);verify(entry['seal'])
    for entry in old['metric_requests']:
        for p in entry.values():verify(p)
    verify(checkpoint['pending_renders'][0]['intent'])
    assert len(list((OUT/'b1-selected-test/attempts').iterdir()))==1
    assert not list((LOCAL/'scores').rglob('.pending-*'))
    assert not list((LOCAL/'samples').glob('.pending-*'))
    assert all((p.parent/'result.json').exists() for p in (LOCAL/'renders/selected').glob('*/intent.json'))
    return dict(status='PASS',samples=1400,sources=200,variants_per_source=7,
        sealed_metric_requests=len(results),metric_families=dict(family_counts),
        unpersisted_metric_intents=0,duplicate_samples=0,duplicate_metric_requests=0,
        pending_renders=0,original_972_samples_unchanged=True,original_2916_metrics_unchanged=True,
        original_render_intent_preserved=True,attempts=['0000'],selected_test_passes=1,
        verified_file_hashes=len(checked),freeze=binding['freeze'],config_sha256=frozen['config_sha256'],
        collection=pin(OUT/'b1-selected-test/collection.json'),scientific_values_summarized=False,
        criteria_analysis=False,scientific_label='EXPLORATORY')

if __name__=='__main__':print(json.dumps(audit(),indent=2))
