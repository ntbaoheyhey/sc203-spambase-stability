"""Join hash-bound W5 audit receipts; no audio access or local statistics."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from prepare_t0 import unpack
from prepare_ear_pair import sha, verified


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    bp=Path('outputs/v25/provenance/w5_asset_bindings_v2.json')
    ip=Path('outputs/v25/cohorts/w5_inventory.json')
    dp=Path('outputs/v25/provenance/w5_domains.json')
    bindings=json.loads(bp.read_text());inventory=json.loads(ip.read_text())
    expected={};binding_keys=set();clean={}
    for cohort,items in bindings['cohorts'].items():
        eligible=set(inventory['cohorts'][cohort]['eligible_sources'])
        assert not eligible & set(inventory['protected_reserve_sources']+inventory['calibration_sources'])
        for item,row in items.items():
            sid=row['source_id'];assert sid in eligible and row['official_split']=='train'
            ck=(cohort,sid)
            assert clean.setdefault(ck,row['arms']['C']['sha256'])==row['arms']['C']['sha256']
            for arm in ['X','V','Cv','S']:
                pin=row['arms'][arm];key=(pin['kernel_ref'],pin['path'])
                candidate=dict(pin,source_id=sid,bindings=[])
                known=expected.setdefault(key,candidate)
                assert all(known[k]==candidate[k] for k in ['sha256','frames','source_id'])
                bk=(cohort,item,sid,arm);assert bk not in binding_keys;binding_keys.add(bk)
                known['bindings'].append(dict(cohort=cohort,item_id=item,source_id=sid,arm=arm))
    assert len(expected)==3388 and len(binding_keys)==4312 and len(clean)==154
    owners=sorted({ref.split('/')[0] for ref,_ in expected})
    observed={};jobs=[];inputs=[dict(ref=str(p),sha256=sha(p)) for p in [bp,ip,dp]]
    for owner in owners:
        job='w5-audit-inputs-'+owner+'-r1';folder=Path('outputs/v25/jobs')/job
        m=json.loads((folder/'manifest.json').read_text());payload=unpack(folder/'run.py');spec=payload['spec']
        assert m['account']==spec['account']==owner and m['script_sha256']==sha(folder/'run.py')
        assert spec['bindings_sha256']==sha(bp) and spec['inventory_sha256']==sha(ip)
        for name,digest in m['source_hashes'].items():
            assert hashlib.sha256(payload['files'][name].encode()).hexdigest()==digest
        pins={(p['kernel_ref'],p['path']):p for p in spec['pins']}
        assert pins=={k:v for k,v in expected.items() if k[0].startswith(owner+'/')}
        entry=dict(job=job,account=owner,status=m['status'],n_expected=len(pins),n_verified=0)
        jobs.append(entry)
        if m['status']!='COMPLETE' or not m.get('end_utc'):continue
        rp,_,result=verified(job,'w5-input-audit/result.json')
        fp=folder/'collected/w5-input-audit/files.jsonl'
        for output in m['outputs']:assert sha(output['path'])==output['sha256']
        assert sha(fp)==result['files_sha256']
        assert result['status']=='COMPLETE_W5_INPUT_AUDIT' and result['owner']==owner
        assert result['bindings_sha256']==sha(bp) and result['inventory_sha256']==sha(ip)
        assert result['official_split']=='train' and not result['reserve_accessed']
        for key in ['decoded_samples','metric_calls','model_calls','labels_produced']:
            assert result[key]==0
        for key in ['finite_samples_verified','threshold_fitting','method_selection']:
            assert result[key] is False
        records=[json.loads(line) for line in fp.read_text().splitlines()]
        assert len(records)==len(pins)==result['n_files']
        assert sum(len(r['bindings']) for r in records)==result['n_bindings']
        assert sum(r['bytes'] for r in records)==result['total_bytes']
        seen=set()
        for row in records:
            key=(row['kernel_ref'],row['path'])
            assert key in pins and key not in seen and key not in observed
            seen.add(key);pin=pins[key]
            assert all(row[k]==pin[k] for k in ['sha256','frames','bindings'])
            assert row['sample_rate']==44100 and row['channels']==2 and row['bytes']>0
            assert row['format'] in ['WAV','WAVEX','RF64'] and row['decoded_samples']==0
            assert row['status']=='SHA_HEADER_VERIFIED'
            observed[key]=dict(job=job,**row)
        assert seen==pins.keys()
        entry.update(n_verified=len(records),result_sha256=sha(rp),files_sha256=sha(fp),
            soundfile_version=result['soundfile_version'],libsndfile_version=result['libsndfile_version'])
        inputs.extend(dict(ref=str(p),sha256=sha(p)) for p in [rp,fp])
    domains=json.loads(dp.read_text());canonical=set()
    for cohort,row in domains['cohorts'].items():
        for sid,pin in row['sources'].items():
            assert clean[(cohort,sid)]==pin['clean_sha256'];canonical.add((cohort,sid))
    assert canonical<=clean.keys()
    output=dict(schema='sc203-v25-W5-input-audit-v1',utc=datetime.now(timezone.utc).isoformat(),
        status='COMPLETE_INPUT_PROVENANCE' if len(observed)==len(expected) and len(canonical)==154 else 'PARTIAL_INPUT_PROVENANCE',
        n_files_expected=len(expected),n_files_verified=len(observed),n_bindings_expected=len(binding_keys),
        n_bindings_verified=sum(len(r['bindings']) for r in observed.values()),
        n_canonical_clean_expected=154,n_canonical_clean_verified=len(canonical),
        all_clean_alias_paths_live_read=False,finite_samples_verified=False,jobs=jobs,inputs=inputs,
        reserve_accessed=False,local_scientific_calls=0,threshold_fitting=False,method_selection=False,
        detector_scoring_started=False,adopted_pairs_required=True)
    Path('outputs/v25/provenance/w5_input_audit.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps({k:output[k] for k in ['status','n_files_verified','n_bindings_verified','n_canonical_clean_verified']}))


if __name__=='__main__':main()
