"""Deterministic metadata-only source isolation; never opens audio/outcome files."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

from account_pool_c2 import c2_guard
from audit_metadata import identities

ROOT = Path(__file__).resolve().parents[3]
META = ROOT.parent/'sonicmaster-kaggle/.qa/sonic-metadata'
C1 = ROOT.parent/'research-v5-panel'
NAMESPACE = 'C2-v32b-20261120'
KINDS = ('mic', 'real', 'clip')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def rank(*parts):
    return digest('|'.join((NAMESPACE, *map(str, parts))).encode('utf-8'))


def write_new(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)+'\n')


def select_sources(eligible):
    """Assign each source one type/variant before within-type split ranking."""
    buckets = defaultdict(list)
    for sid, rows in eligible.items():
        kinds = {r['degradation'] for r in rows}
        kind = min(kinds, key=lambda k: (rank('type',sid,k),k))
        row = min((r for r in rows if r['degradation']==kind),
                  key=lambda r: (rank('variant',sid,r['row_id']),r['row_id']))
        buckets[kind].append(row)
    dev, confirm = [], []
    for kind in KINDS:
        ordered = sorted(buckets[kind],key=lambda r:(rank('split',r['source_id']),r['source_id']))
        assert len(ordered)>=128, 'Insufficient assigned sources; do not substitute a degradation'
        confirm.extend(dict(row,role='confirm') for row in ordered[:80])
        dev.extend(dict(row,role='dev_fit',pilot=False) for row in ordered[80:112])
        select = ordered[112:128]
        pilot = {r['source_id'] for r in sorted(select,key=lambda r:(rank('pilot',r['source_id']),r['source_id']))[:8]}
        dev.extend(dict(row,role='dev_select',pilot=row['source_id'] in pilot) for row in select)
    all_rows=dev+confirm
    assert len(all_rows)==len({r['source_id'] for r in all_rows})==384
    assert len(dev)==144 and len(confirm)==240
    assert Counter(r['role'] for r in dev)=={'dev_fit':96,'dev_select':48}
    assert sum(r['pilot'] for r in dev)==24
    return dev,confirm,{kind:len(buckets[kind]) for kind in KINDS}


def main():
    c2_guard()
    assert Path.cwd().resolve()==ROOT
    out=ROOT/'outputs/lanes/c2/cohorts'
    assert not out.exists(), 'Cohort lock is immutable; do not overwrite or silently reselect'
    power_manifest=ROOT/'outputs/lanes/c2/jobs/c2-design-power-r1/manifest.json'
    manifest=json.loads(power_manifest.read_text())
    pin=next(p for p in manifest['outputs'] if p['path'].endswith('/result.json'))
    raw=(ROOT/pin['path']).read_bytes()
    assert digest(raw)==pin['sha256'] and manifest['status']=='COMPLETE' and manifest['private_verified']
    power_sha=pin['sha256']
    power=json.loads(raw)
    assert power['status']=='COMPLETE_C2_SYNTHETIC_POWER' and not power['observed_data_used']
    assert power['plan_sha256']==digest((ROOT/'docs/lanes/c2/POWER_PLAN.md').read_bytes())
    code_path='scripts/lanes/c2/lock_cohorts.py'
    for path in [code_path,'docs/lanes/c2/DATA_SELECTION_CRITERIA.md','docs/lanes/c2/POWER_PLAN.md']:
        assert subprocess.check_output(['git','show','HEAD:'+path],cwd=ROOT)==(ROOT/path).read_bytes(), 'Commit selection rules before selecting'
    c1_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=C1,text=True).strip()
    exclusions,pins=set(),[]
    paths=sorted((C1/'outputs').glob('v*/cohorts/*.json'))
    paths+=sorted((C1/'outputs/v25/jobs').glob('v30-h*/manifest.json'))
    for path in paths:
        raw=path.read_bytes();ids=identities(json.loads(raw));relative=str(path.relative_to(C1))
        committed=subprocess.run(['git','show',c1_head+':'+relative],cwd=C1,capture_output=True)
        assert committed.returncode==0, 'New C1 identity file not committed: '+relative
        assert ids==identities(json.loads(committed.stdout)), 'C1 has uncommitted identity changes: '+relative
        exclusions.update(ids)
        pins.append(dict(path=relative,sha256=digest(raw),committed_sha256=digest(committed.stdout),identity_count=len(ids)))
    previous=json.loads((ROOT/'outputs/lanes/c2/data_audit.json').read_text())
    assert set(previous['excluded_source_ids'])<=exclusions, 'Refresh must not lose historical exclusions'
    receipt_raw=(META/'receipt.json').read_bytes();receipt=json.loads(receipt_raw)
    assert digest(receipt_raw)=='c3fbba907378df5e399e1d5a57b74a8f39c4d27ac4333268fc652165939d0ecc'
    assert not receipt['audio_accessed']
    counts=Counter();splits=defaultdict(set);windows=defaultdict(set);eligible=defaultdict(list)
    for shard in receipt['files']:
        raw=(META/shard['path']).read_bytes();assert digest(raw)==shard['sha256']
        lines=raw.splitlines();assert len(lines)==shard['rows']
        for ordinal,line in enumerate(lines):
            item=json.loads(line);meta=item['meta']
            if isinstance(meta,str):meta=json.loads(meta)
            sid=str(meta['source_id']);counts[sid]+=1;splits[sid].add(meta['split'])
            windows[sid].add((meta['clip_start'],meta['clip_end']))
            effects=meta['degradations_specifics'];hidden=meta.get('hidden_clipping')
            if (meta['split']!='train' or sid in exclusions or meta.get('vocalinstrumental')!='vocal'
                or len(meta['degradations'])!=1 or len(effects)!=1 or effects[0] not in KINDS
                or not isinstance(hidden,list) or not hidden or hidden[0] is not False
                or meta['clip_end']-meta['clip_start']!=30 or item['input_sr']!=44100 or item['gt_sr']!=44100):
                continue
            assert isinstance(meta['prompt'],str) and meta['prompt'].strip()
            eligible[sid].append(dict(source_id=sid,row_id=item['id'],degradation=effects[0],
                inner_split='train',vocal_label='upstream_metadata_vocal',sample_rate=44100,
                clip_start=meta['clip_start'],clip_end=meta['clip_end'],prompt=meta['prompt'],
                seed=0,metadata_shard=shard['path'],metadata_shard_sha256=shard['sha256'],
                row_ordinal_zero_based=ordinal,metadata_row_sha256=digest(line)))
    assert all(len(s)==1 for s in splits.values()), 'Cross-split source leakage'
    eligible={sid:rows for sid,rows in eligible.items() if counts[sid]==7 and len(windows[sid])==1}
    dev,confirm,assigned_counts=select_sources(eligible)
    assert not ({r['source_id'] for r in dev+confirm}&exclusions)
    # Identity lists may not change during selection; unrelated C1 commits are harmless.
    for pin in pins:
        path=C1/pin['path']
        current=path.read_bytes()
        assert identities(json.loads(current))==identities(json.loads(subprocess.check_output(['git','show',c1_head+':'+pin['path']],cwd=C1)))
    created=datetime.now(timezone.utc).isoformat()
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    common=dict(schema='C2_METHOD_B_COHORT_V1',created_utc=created,dataset=receipt['dataset'],
        dataset_revision=receipt['revision'],metadata_receipt_sha256=digest(receipt_raw),
        selection_code_sha256=digest((ROOT/code_path).read_bytes()),selection_commit=head,
        namespace=NAMESPACE,checkpoint_training_exposure='UNKNOWN',artist_album_independence='UNPROVED',
        unit='source; one variant per source',degradations=list(KINDS),
        waveform_hash_status='PENDING_KAGGLE_STAGING; identity/variant membership already locked',
        scientific_outcomes_used=False,power_result_sha256=power_sha)
    out.mkdir()
    for name,rows in [('dev',dev),('confirm',confirm)]:
        write_new(out/(name+'.json'),dict(common,cohort=name,n_sources=len(rows),items=rows))
    report=dict(status='LOCKED_METADATA_COHORTS',created_utc=created,c1_identity_commit=c1_head,
        c2_selection_commit=head,selection_rule='SHA256 UTF-8 pipe-delimited namespace|stage|source_id[|type or row]; lexical tie-break; confirm first80, fit next32, select next16/type; pilot first8 by separate hash',
        eligibility_candidate_union=len(eligible),assigned_candidate_counts=assigned_counts,
        exclusion_source_count=len(exclusions),excluded_source_ids=sorted(exclusions),input_pins=pins,
        selection_criteria_sha256=digest((ROOT/'docs/lanes/c2/DATA_SELECTION_CRITERIA.md').read_bytes()),
        power_result_sha256=common['power_result_sha256'],
        cohorts={name:dict(path=str((out/(name+'.json')).relative_to(ROOT)),sha256=digest((out/(name+'.json')).read_bytes()),n_sources=n) for name,n in [('dev',144),('confirm',240)]},
        disjoint=True,all_inner_train=True,one_variant_per_source=True,no_prior_exposure_ids=True,
        audio_accessed=False,outcome_files_opened=False,metric_calls=0)
    write_new(out/'lock.json',report)
    print(json.dumps({k:report[k] for k in ['status','c1_identity_commit','exclusion_source_count','cohorts']}))


if __name__=='__main__':
    main()
