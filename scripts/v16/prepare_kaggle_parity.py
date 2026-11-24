"""Prepare a CPU-only baseline audit, using the exact scorer from run1400."""
from common import *
import ast
import base64
import csv
import zlib


def main():
    ctx=launch('prepare-kaggle-cpu-parity','scripts/v16/prepare_kaggle_parity.py')
    light=OUT/'local-only/run1400_handoff_light'
    kernel=OUT/'local-only/run1400-wavs-sdkfix/k1/parallel-kernel-source.txt'
    tree=ast.parse(kernel.read_text())
    node=next(n for n in tree.body if isinstance(n,ast.Assign)
        and any(isinstance(t,ast.Name) and t.id=='SCORER_BUNDLE' for t in n.targets))
    source=json.loads(zlib.decompress(base64.b64decode(ast.literal_eval(node.value))))
    provenance=read(light/'raw_metrics/shard1/provenance.json')
    for name,expected in provenance['upstream_sha256'].items():
        assert hashlib.sha256(source[name].encode()).hexdigest()==expected
    manifest=list(csv.DictReader((light/'manifest1400.csv').open(encoding='utf-8-sig')))
    selected=sorted(manifest,key=lambda r:hashlib.sha256((r['sample_id']+'v16-parity').encode()).hexdigest())[:50]
    inv={(r['sample_id'],r['branch']):r['sha256'] for r in csv.DictReader((light/'sonicmaster_wav/audio_inventory.csv').open(encoding='utf-8-sig'))}
    scores={(r['sample_id'],r['branch'],r['metric']):float(r['value']) for r in csv.DictReader((light/'raw_metrics/evaluation/per_sample.csv').open(encoding='utf-8-sig'))}
    rows=[]
    for r in selected:
        sid=r['sample_id'];rows.append(dict(sample_id=sid,specifics=r['degradations_specifics'].split(';'),
            hashes={b:inv[(sid,b)] for b in ['input','vae','sonicmaster','clean']},
            expected={b:{m:v for (s,br,m),v in scores.items() if s==sid and br==b} for b in ['input','vae','sonicmaster']}))
    payload=dict(source={k:v for k,v in source.items() if k!='run_audit.py'},rows=rows,packages=provenance['packages'])
    raw=json.dumps(payload).encode();encoded=base64.b64encode(zlib.compress(raw)).decode()
    stage=OUT/'local-only/kaggle-cpu-parity';stage.mkdir()
    code=Path('scripts/v16/kaggle_parity_worker.py').read_text().replace('__PARITY_PAYLOAD__',encoded)
    compile(code,'run.py','exec');(stage/'run.py').write_text(code)
    meta={'id':'aajayagh/sc203-v16-cpu-parity-20261108-a1','title':'SC203 v16 CPU parity 20261108 a1',
        'is_private':True,'enable_gpu':False,'enable_tpu':False,'enable_internet':True,
        'kernel_sources':[f'aajayagh/sonicmaster-1400-infer-{k}' for k in range(1,5)],
        'session_timeout_seconds':3600}
    dest=OUT/'kaggle-cpu-parity';dest.mkdir()
    put(dest/'prepared.json',{'utc':now(),'script':artifact(stage/'run.py'),'metadata':meta,
        'payload_sha256':hashlib.sha256(raw).hexdigest(),'source':artifact(kernel),'expected_samples':50,
        'new_methods_scored':False,'selection':False,'gpu_hours':0})
    record(ctx,'v16_prepare_kaggle_cpu_parity',[dest/'prepared.json'],status='prepared_not_submitted')
    print(json.dumps({'status':'prepared','bytes':len(code),'samples':50,'gpu_hours':0}))


if __name__=='__main__':main()
