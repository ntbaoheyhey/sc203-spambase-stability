"""Exact audio identity audit only; no metric/test scoring or split edits."""
from continuation_common import *
import collections
import numpy as np
import soundfile as sf

def main():
    ctx=begin('audio_identity_repair1','scripts/v12/audit_audio_identity.py',900);mutex=guard()
    dest=CONT/'audio-identity-repair1'
    split=read(V11/'split-final.json');rows=split['rows'];assert len(rows)==474
    plan={'utc':now(),'scope':'SHA256 of files and decoded PCM only; no metric scoring, model selection or split changes','cohort':474,'split':artifact(V11/'split-final.json'),'definition':'Exact native/channel-adapted float32 PCM equality; cannot exclude same track with different crop, gain, encoding or near-duplicates','roles':['input','target']}
    put(dest/'audio-identity-plan.json',plan);checks=[];groups=collections.defaultdict(list)
    for i,row in enumerate(rows):
        stop();folder=V8/'inputs/audio'/row['id'];receipt=read(folder/'audio.json')
        assert receipt['source_id']==row['source_id']
        for role in ['input','target']:
            path=folder/(role+'.flac');assert sha(path)==receipt['files'][path.name]
            pcm,sr=sf.read(path,dtype='float32',always_2d=True)
            assert sr==row['input_sr' if role=='input' else 'gt_sr']
            native=np.ascontiguousarray(pcm.T)
            native_hash=hashlib.sha256(native.tobytes()).hexdigest()
            if native.shape[0]==1:canonical=np.repeat(native,2,axis=0)
            else:canonical=native
            checksum=hashlib.sha256(canonical.tobytes()).hexdigest()
            if 'formats' in receipt:
                assert native_hash==receipt['formats'][path.name]['native_pcm_sha256']
                assert checksum==receipt['formats'][path.name]['canonical_pcm_sha256']
            else:
                assert checksum==receipt['pcm_sha256'][path.name]
            result={'source_id':row['source_id'],'id':row['id'],'split':row['v11_split'],'role':role,'path':str(path),'file_sha256':receipt['files'][path.name],'pcm_sha256':checksum,'frames':len(pcm),'sample_rate':sr}
            checks.append(result);groups[(sr,len(pcm),checksum)].append(result)
        if (i+1)%50==0:print('identity',i+1,'/474 sources',flush=True)
    repeated=[g for g in groups.values() if len(g)>1]
    cross_source=[g for g in repeated if len({r['source_id'] for r in g})>1]
    cross_split=[g for g in cross_source if len({r['split'] for r in g})>1]
    result={'utc':now(),'status':'PASS_no_exact_cross_source_duplicates' if not cross_source else 'duplicates_detected_no_split_change','sources':474,'files_checked':len(checks),'split_counts':dict(collections.Counter(r['v11_split'] for r in rows)),'cross_source_duplicate_groups':cross_source,'cross_split_duplicate_groups':cross_split,'within_source_equal_input_target':[g[0]['source_id'] for g in repeated if len({r['source_id'] for r in g})==1],'checks':checks,'wall_s':time.monotonic()-ctx['start'],'cpu_s':time.process_time()-ctx['cpu_start'],'limit':plan['definition']}
    put(dest/'audio-identity-audit.json',result)
    record(ctx,'continuation_audio_identity',plan,[dest/'audio-identity-plan.json',dest/'audio-identity-audit.json'],parent='v12_pilot_inputs',split='all_splits_hash_only_no_scoring')
    print('DONE identity',len(checks),'cross-source',len(cross_source),'cross-split',len(cross_split),flush=True)

if __name__=='__main__':
    logged('audio_identity_repair1')
    try:main()
    except Exception:traceback.print_exc();raise SystemExit(1)
