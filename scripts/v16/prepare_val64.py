"""Pin validation data, stratified generation order and the WS4 budget before launch."""
from common import *
import base64
from collections import defaultdict,deque
import zlib


def main():
    ctx=launch('prepare-val64','scripts/v16/prepare_val64.py',device='local-packaging')
    base=Path('outputs/v5_panel_20261106T025157Z')
    panel=base/'b1/download'/base/'b1/panel'
    inputs=read(panel/'input_manifest.json')
    assert len(inputs['rows'])==64 and len({r['source_id'] for r in inputs['rows']})==64
    groups=defaultdict(list)
    for row in inputs['rows']:
        assert row['official_split']=='val'
        r=dict(row,hashes={role:inputs['files']['audio/'+row['id']+'/'+role+'.flac'] for role in ['input','target']})
        for role,h in r['hashes'].items():assert sha(panel/'audio'/r['id']/(role+'.flac'))==h
        groups[r['group']].append(r)
    queues={k:deque(sorted(v,key=lambda r:hashlib.sha256((r['source_id']+'v16-val').encode()).hexdigest())) for k,v in groups.items()}
    rows=[]
    while any(queues.values()):
        for k in sorted(queues):
            if queues[k]:rows.append(queues[k].popleft())
    assets=base/'accounts/lquangnhtt/sc203-frozen-assets-20261106/payload/SC203_ASSETS.json'
    prior=read(base/'accounts/lquangnhtt/sc203-development-20261106/verified.json')
    spec={'utc':now(),'rows':rows,'assets_manifest_sha256':sha(assets),
        'archive_sha256':prior['files']['SC203_development.bin']['sha256'],
        'code_commit':'ab32b2d456e461b6bbc188d666caf2eabefa2f31',
        'weights_sha256':'d6af20753f79824321b62a797780ff04ff277590804793f56bd83a2f3b7a5ed4',
        'selection_order':'Round-robin sorted degradation groups; source SHA256(source_id+v16-val) within group; no metric selection.',
        'subset_rationale':'64 existing official-val sources, one variant per source; all seven variants exceed approved budget/available cached input scope.',
        'old_sonicmaster_reuse':False,'old_cache_mismatch':'v5 transformer float16 AMP vs run1400 float32',
        'worker_deadline_s':900,'session_timeout_s':1200,'reserved_t4_hours':1.0,
        'maximum_allocated_t4_count':2,'startup_finalization_margin_s':600}
    folder=OUT/'kaggle-val64';folder.mkdir();put(folder/'spec.json',spec)
    local=OUT/'local-only/kaggle-val64';local.mkdir()
    payload=base64.b64encode(zlib.compress(json.dumps(spec).encode())).decode()
    script=Path('scripts/v16/val64_kernel.py').read_text().replace('__VAL_PAYLOAD__',payload)
    compile(script,'run.py','exec');(local/'run.py').write_text(script)
    meta={'id':'lquangnhtt/sc203-v16-val64-20261108-a1','title':'SC203 v16 val64 20261108 a1',
        'datasets':['lquangnhtt/sc203-development-20261106','lquangnhtt/sc203-frozen-assets-20261106'],
        'private':True,'gpu':True,'session_timeout_seconds':1200}
    put(folder/'prepared.json',{'utc':now(),'script':artifact(local/'run.py'),'spec':artifact(folder/'spec.json'),
        'metadata':meta,'status':'prepared_not_submitted'})
    record(ctx,'v16_prepare_val64',[folder/'prepared.json',folder/'spec.json'],status='prepared_not_submitted',
        split='official_val',seed=0)
    print(json.dumps({'status':'prepared','sources':64,'groups':{k:len(v) for k,v in groups.items()},'t4_cap':1}))


if __name__=='__main__':main()
