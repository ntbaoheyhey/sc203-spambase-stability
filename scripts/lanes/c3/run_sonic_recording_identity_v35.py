"""Build the seven outcome-blind C1-185 comparisons and collect only their identity evidence."""
import argparse
import csv
import fcntl
import hashlib
import io
import json
from pathlib import Path
import sys

from guard_c3 import guard
from kaggle_v34 import collect, program, submit
from run_sonic_eval_v35 import OUT, inspect_stage, named_shards, stage_spec
from sonic_val_population_v35 import git
from splits_v33 import META

WORKER = Path('src/lanes/c3/sonic_recording_identity_v35.py')
CANDIDATES_COMMIT = '812e1afd9f505b010817daea2e13f5c524f97cd5'
sys.path.insert(0,str(WORKER.resolve().parent))
from sonic_recording_identity_v35 import CANDIDATES_SHA, PAIRS, RATE, REVISION, check_metadata, validate_scope


def specification(owner, name):
    raw=git('show',CANDIDATES_COMMIT+':docs/v35/sonic_val/recording_candidates.csv')
    if hashlib.sha256(raw).hexdigest()!=CANDIDATES_SHA:
        raise ValueError('C1-185 source list digest differs')
    sources={}; pairs=[]
    for r in csv.DictReader(io.StringIO(raw.decode())):
        if (r['val_role']!='held_out_for_design' or r['other_role']!='upstream_train'
                or r['same_duration']!='True' or r['other_project_groups']!='POOL_TRAIN'
                or int(r['nominal_overlap_s'])<=0):
            continue
        pairs.append(dict(val_id=r['val_id'],train_id=r['other_id']))
        for side,split in [('val','val'),('other','train')]:
            sid=r[side+'_id']
            source=dict(row_id=sid+'_deg1',split=split,group='POOL_TRAIN' if split=='train' else r['val_role'],
                        parquet=r[side+'_parquet'],row0=int(r[side+'_row0']),title=r[side+'_title'],
                        start=int(r[side+'_clip_start_s']),end=int(r[side+'_clip_end_s']),duration=int(r[side+'_duration_s']))
            if sources.setdefault(sid,source)!=source:
                raise ValueError('Inconsistent source locator across pairs')
    spec=dict(ref=owner+'/'+name,revision=REVISION,candidate_sha256=CANDIDATES_SHA,pairs=pairs,sources=sources)
    validate_scope(spec)
    receipt=json.loads((META/'receipt.json').read_bytes())
    if receipt['revision']!=REVISION or receipt['dataset']!='amaai-lab/SonicMasterDataset' or receipt['audio_accessed']:
        raise ValueError('Expected original metadata-only source census')
    digests={Path(r['path']).name:r['sha256'] for r in receipt['files']}
    for sid,source in sources.items():
        shard=Path(source['parquet']).stem+'.json'
        metadata=(META/shard).read_bytes()
        if hashlib.sha256(metadata).hexdigest()!=digests[shard]:
            raise ValueError('Metadata source differs from its census digest')
        obj=json.loads(metadata.splitlines()[source['row0']])
        check_metadata(sid,source,obj['id'],obj['meta'])
    for path in sorted(OUT.glob('sc203-c3-v34-val-eval-stage-*-r*/manifest.json')):
        m=json.loads(path.read_bytes())
        if m['status']!='FINAL' or not any(r['row_id']==s['row_id'] for r in m['rows']
                                           for s in sources.values() if s['split']=='val'):
            continue
        owner_id,stage_name=m['ref'].split('/')
        frozen=stage_spec(named_shards(stage_name))
        m=inspect_stage(path,owner_id,stage_name,frozen)
        locators={r['row_id']:(r['parquet_path'],r['row_ordinal_zero_based']) for r in frozen['rows']}
        for row in m['rows']:
            source=sources.get(row['source_id'])
            if (not source or source['split']!='val' or row['row_id']!=source['row_id']
                    or row['status']!='READY'):
                continue
            if locators[row['row_id']]!=(source['parquet'],source['row0']):
                raise ValueError('Staged clean source used a different original Parquet row')
            loc=row['c']
            if ('stage' in source and source['stage']['sha256']!=loc['sha256']):
                raise ValueError('Contradictory clean identity across staged validation rows')
            source.setdefault('stage',loc)
    validate_scope(spec)
    return spec,sorted({r['stage']['ref'] for r in sources.values() if 'stage' in r})


def collect_identity(owner,name):
    ref=owner+'/'+name
    folder=OUT/name
    state,files=collect(owner,name,{'pairs.csv','result.json'},'recording_identity',folder,
                        include_failed=True,optional_on_failure={'pairs.csv','result.json'},allow_empty_failure=True)
    if state not in ('COMPLETE','ERROR','CANCELLED','CANCEL_ACKNOWLEDGED'):
        return
    path='https://www.kaggle.com/code/'+ref+'/log'
    observed=state+'. Lượt thu này chưa có bảng nhận dạng hoàn chỉnh.'
    actual=''
    if {'pairs.csv','result.json'}<=files:
        result=json.loads((folder/'result.json').read_bytes())
        with (folder/'pairs.csv').open(newline='') as stream: rows=list(csv.DictReader(stream))
        spec,_=specification(owner,name)
        if (result['ref']!=ref or result['version']!=1 or result['revision']!=REVISION
                or result['candidate_sha256']!=CANDIDATES_SHA or result['n_degrees_of_degradation_scored']!=0
                or len(rows)!=7 or {(r['val_id'],r['train_id']) for r in rows}!=PAIRS.keys()):
            raise ValueError('Identity export does not match C1-185')
        verified={k:0 for k in ('VERIFIED_MATCH','DIFFERENT_ALIGNED_AUDIO','UNRESOLVED')}
        checked=0; used=set()
        for row in rows:
            checked_n=int(row['checked_frames']); active=int(row['usable_frames'])
            if not 0<=active<=checked_n<=PAIRS[row['val_id'],row['train_id']]*RATE:
                raise ValueError('Unexpected checked or active support')
            for side in ('val','train'):
                sid=row[side+'_id']; target=spec['sources'][sid]
                if (row['revision']!=REVISION or row[side+'_row_id']!=target['row_id']
                        or int(row[side+'_row0'])!=target['row0'] or row[side+'_parquet']!=target['parquet']):
                    raise ValueError('Result points to a different original clean row')
                if checked_n:
                    lo,hi=int(row[side+'_begin_frame']),int(row[side+'_end_frame'])
                    if (hi-lo!=checked_n or lo<float(row['nominal_start_s'])*RATE
                            or hi>float(row['nominal_end_s'])*RATE):
                        raise ValueError('Aligned coordinates do not describe the checked duration')
                    used.add(sid)
            if row['verdict']=='VERIFIED_MATCH' and (
                    (row['reason'],row.get('verification')) not in
                    {('EXACT_ACTIVE_STEREO_PCM','NATIVE_STEREO_PCM_SHA256'),
                     ('ALIGNED_ACTIVE_V14','ORIGINAL_SPAN_AND_BLOCK_REDUCTION')}):
                raise ValueError('Verified link lacks its independent check')
            verified[row['verdict']]+=1; checked+=int(checked_n>0)
        if result['verdicts']!=verified or result['n_checked']!=checked:
            raise ValueError('Coverage or decision counts differ')
        actual=len(used);path=str(folder/'pairs.csv')
        observed=(f"{state}, kiểm {checked}/7 cặp, {verified['VERIFIED_MATCH']} cùng bản thu, "
                  f"{verified['DIFFERENT_ALIGNED_AUDIO']} có bằng chứng khác đoạn âm và "
                  f"{verified['UNRESOLVED']} chưa phân định. Chỉ dùng gt_flac.")
    with (OUT.parent/'RUNS.csv').open('a+',newline='') as stream:
        fcntl.flock(stream,fcntl.LOCK_EX);stream.seek(0);reader=csv.DictReader(stream)
        if any(r['kaggle_ref']==ref for r in reader):
            return
        csv.DictWriter(stream,fieldnames=reader.fieldnames).writerow(dict(
            id=name,purpose='C1-185, nhận dạng bản thu ở đoạn sạch chồng nhau',
            configuration='C1-185 '+CANDIDATES_SHA+', native PCM và quy tắc waveform v14',
            commit='C1-185 '+CANDIDATES_COMMIT+', v14 ee1580f111, private kernel v1',
            dataset='SonicMaster, 4 VAL và 7 POOL_TRAIN',
            key_result=observed,gpu_hours=0,claim_id='C3',n_sources=actual,kaggle_ref=ref,result_path=path))
    print(observed,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('prepare','submit','collect'));p.add_argument('owner');p.add_argument('name')
    args=p.parse_args()
    ref=args.owner+'/'+args.name
    guard(args.owner,ref)
    if not args.name.startswith('sc203-c3-v34-val-train-recording-id7-r'):
        p.error('Expected the seven-pair C1-185 recording check')
    if args.action=='collect':
        collect_identity(args.owner,args.name)
    else:
        spec,refs=specification(args.owner,args.name)
        print('C1-185:',len(spec['pairs']),'pairs,',len(spec['sources']),'distinct rows,',
              sum('stage' in s for s in spec['sources'].values()),'exact deg1 stage locators',flush=True)
        worker=program(WORKER,spec,'recording_identity')
        if args.action=='submit':
            submit(args.owner,args.name,worker,kernels=refs,internet=True,timeout=2700)
