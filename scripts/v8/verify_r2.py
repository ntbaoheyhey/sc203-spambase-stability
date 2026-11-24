"""Verify complete shard evidence and CPU replay before append-only registration."""
import argparse,fcntl,hashlib,math
from pathlib import Path
import numpy as np
from sonic_refine.common import read_json,read_jsonl,write_json,sha,digest,canonical,now
from sonic_v8.audio_io import load_audio
from sonic_v8.statistics import frechet_scipy
from sonic_panel.metrics import frechet_distance
OUT=Path('outputs/v8_20261107T051659Z');SAMPLES=1320960

def main(index):
    assert not Path('STOP').exists()
    parent=OUT/f'r2-s{index}';evidence=Path(read_json(parent/'collection.json')['evidence'])
    verification=parent/'verification.json'
    if verification.exists():
        assert read_json(verification)['status']=='verified'
        print('Already verified; preserve receipt');return
    assert not (evidence/'failure.json').exists()
    spec=read_json(evidence/'spec.json');assert sha(evidence/'spec.json')==sha(parent/'spec.json')
    assert read_json(evidence/'completion.json')['n']==len(spec['rows'])==237
    for name,item in read_json(evidence/'artifact-manifest.json')['files'].items():
        assert sha(evidence/name)==item['sha256']
    cpu=read_json(parent/'cpu-replay/collection.json');replay_path=Path(cpu['evidence'])/'replay.json';replay=read_json(replay_path)
    assert replay['status']=='verified' and replay['spec_sha256']==sha(evidence/'spec.json')
    assert replay['selection_sha256']==sha(OUT/'r2-replay-selection.json')
    expected_ids=set(read_json(OUT/'r2-replay-selection.json')['ids']) & {r['id'] for r in spec['rows']}
    assert replay['n_sources']==len(expected_ids) and {r['id'] for r in replay['checks']}==expected_ids
    registry=[];embs={kind:{role:[] for role in ['baseline','input','target']} for kind in ['v5','original']}
    for row in spec['rows']:
        folder=evidence/'baseline'/row['id'];inference=read_json(folder/'receipt.json')
        assert inference['identity_sha256']==spec['identity_sha256'] and inference['config']==spec['config']
        assert sha(folder/'audio.npy')==inference['output_sha256'] and sha(folder/'roundtrip.npy')==inference['roundtrip_sha256']
        wave=np.load(folder/'audio.npy',allow_pickle=False)
        assert wave.shape==(2,SAMPLES) and wave.dtype==np.float32 and np.isfinite(wave).all() and np.max(np.abs(wave))<=1
        for role in ['baseline','input','target']:
            path=evidence/'metrics'/role/(row['id']+'.json');rec=read_json(path)
            assert rec['identity_sha256']==spec['identity_sha256'] and rec['config']==spec['config']
            assert set(rec['metrics']['attributes'])==set(row['specifics'])
            audio=wave if role=='baseline' else load_audio(OUT/'inputs/audio'/row['id']/(role+'.flac'))[:,:SAMPLES]
            assert digest({'shape':list(audio.shape),'pcm_sha256':hashlib.sha256(audio.tobytes()).hexdigest()})==rec['waveform_sha256']
            for kind,name in [('v5','metrics'),('original','original_clap')]:
                p=evidence/name/role/(row['id']+'.npy');r=read_json(p.with_suffix('.json'))
                assert sha(p)==r['embedding_sha256'] and r['identity_sha256']==spec['identity_sha256']
                emb=np.load(p,allow_pickle=False);assert emb.shape==(512,) and np.isfinite(emb).all()
                embs[kind][role].append(emb)
            registry.append({'key':['R2',role,row['id']],'row':row,'config':spec['config'],'generation_seed':0,
                             'metric_receipt':str(path),'metric_receipt_sha256':sha(path),'inference_receipt':str(folder/'receipt.json'),
                             'inference_receipt_sha256':sha(folder/'receipt.json'),'spec_sha256':sha(evidence/'spec.json'),
                             'cpu_replay_sha256':sha(replay_path),'status':'verified'})
    fad_checks=[]
    for kind,roles in embs.items():
        for role in ['baseline','input','target']:
            x,y=np.stack(roles[role]),np.stack(roles['target'])
            primary=frechet_distance(x,y);independent=frechet_scipy(x,y)
            fad_checks.append({'kind':kind,'role':role,'primary':primary,'independent':independent,'abs_error':abs(primary-independent),'ok':abs(primary-independent)<=1e-7})
    path=parent/'fad-independent.json'
    if path.exists():assert read_json(path)['checks']==fad_checks
    else:write_json(path,{'utc':now(),'status':'verified' if all(x['ok'] for x in fad_checks) else 'mismatch','checks':fad_checks})
    assert all(x['ok'] for x in fad_checks),'Keep FAD mismatch; do not register'
    ledger=read_json(OUT/'budget-ledger.json')
    with (OUT/'registry.jsonl').open('a+') as stream:
        fcntl.flock(stream,fcntl.LOCK_EX|fcntl.LOCK_NB);stream.seek(0)
        old={tuple(r['key']):r for r in [__import__('json').loads(s) for s in stream if s.strip()]}
        for r in registry:
            key=tuple(r['key'])
            if key in old:assert old[key]==r
            else:stream.write(canonical(r)+'\n')
        stream.flush();__import__('os').fsync(stream.fileno())
    write_json(verification,{'utc':now(),'status':'verified','n_sources':237,'registry_records':len(registry),
                            'cpu_sources':len(expected_ids),'cpu_replay_sha256':sha(replay_path),
                            'fad_independent_sha256':sha(path),'spec_sha256':sha(evidence/'spec.json'),
                            'gpu_charged_t4_hours':ledger['charged_t4_hours']})
    if index==1:
        charged=ledger['attempts']['r2-s1']['charged_t4_hours'];estimate=charged*1.25
        r2=sum(v['charged_t4_hours'] for k,v in ledger['attempts'].items() if k.startswith('r2-'))
        projected=r2+estimate
        write_json(OUT/'r2-after-s1-projection.json',{'utc':now(),'decision':'within_r2_budget' if projected<=7 and ledger['charged_t4_hours']+estimate<=58 else 'stop_budget','ledger_sha256':sha(OUT/'budget-ledger.json'),'r2_spent':r2,'remaining_sources':237,'estimate_with_margin':estimate,'projected_r2_total':projected,'margin':1.25,'method':'same-sized shard, measured charge including setup and both allocated GPUs'})
    write_json(OUT/'status.json',{'utc':now(),'stage':'R2','status':f'shard_{index}_verified','gpu_charged_t4_hours':ledger['charged_t4_hours'],'phase_cap_t4_hours':60,'submission_limit':58,'next':'submit bounded shard 2 after budget gate' if index==1 else 'aggregate and judge R2 tables'})
    print({'shard':index,'status':'verified','cpu_sources':len(expected_ids)})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--index',type=int,required=True);a=p.parse_args();main(a.index)
