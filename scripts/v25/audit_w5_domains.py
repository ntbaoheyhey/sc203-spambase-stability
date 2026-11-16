"""Bind verified remote T6 labels to sealed W5 identities without local science."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from prepare_t0 import unpack
from prepare_ear_pair import sha


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    bindings_path=Path('outputs/v25/provenance/w5_asset_bindings_v2.json')
    inventory_path=Path('outputs/v25/cohorts/w5_inventory.json')
    bindings=json.loads(bindings_path.read_text());inventory=json.loads(inventory_path.read_text())
    expected={name:set(c['eligible_sources']) for name,c in inventory['cohorts'].items()}
    expected_ids=set().union(*expected.values())
    assert len(expected_ids)==154 and not expected['phase_r']&expected['fgd_dev']
    assert not expected_ids&set(inventory['protected_reserve_sources']+inventory['calibration_sources'])
    cleans={}
    for cohort,items in bindings['cohorts'].items():
        assert {r['source_id'] for r in items.values()}==expected[cohort]
        for row in items.values():cleans.setdefault(row['source_id'],set()).add(row['arms']['C']['sha256'])
    labels={};inputs=[dict(ref=str(p),sha256=sha(p)) for p in [bindings_path,inventory_path]]
    for path in sorted(Path('outputs/v25/jobs').glob('w5-domains-*/manifest.json')):
        manifest=json.loads(path.read_text())
        if manifest['status']!='COMPLETE' or not manifest.get('end_utc'):continue
        folder=path.parent;spec=unpack(folder/'run.py')['spec']
        files={}
        for suffix in ['result.json','environment.json','per_source.jsonl','vocal_labels.csv']:
            file=folder/'collected/v25-vocals'/suffix
            assert any(o['path']==str(file) and o['sha256']==sha(file) for o in manifest['outputs'])
            files[suffix]=file;inputs.append(dict(ref=str(file),sha256=sha(file)))
        result=json.loads(files['result.json'].read_text());env=json.loads(files['environment.json'].read_text())
        assert result['status']=='COMPLETE_VOCAL_LABELS' and result['split']=='train' and result['numeric_tests']==4
        assert sha(files['vocal_labels.csv'])==result['labels_sha256']
        assert env['checkpoints']==spec['expected_checkpoints'] and env['settings']==spec['expected_settings']
        records=[json.loads(line) for line in files['per_source.jsonl'].read_text().splitlines()]
        source_pins={r['source_id']:r for r in spec['sources']}
        assert len(records)==len(source_pins)==len(manifest['source_ids'])==result['n_sources']
        assert {r['source_id'] for r in records}==set(manifest['source_ids'])==set(source_pins)
        for row in records:
            sid=row['source_id'];pin=source_pins[sid]
            assert sid in expected_ids and sid not in labels,'Unexpected or duplicated classification source'
            assert cleans[sid]=={row['clean_sha256']} and row['clean_sha256']==pin['sha256']
            assert row['clean_ref']==pin['ref'] and row['split']=='train'
            assert row['settings']==spec['expected_settings'] and row['checkpoints']==spec['expected_checkpoints']
            assert row['vocal_class'] in ['vocal','no_vocal','ambiguous']
            labels[sid]=dict(source_id=sid,domain=row['vocal_class'],clean_sha256=row['clean_sha256'],
                job=folder.name,kernel_ref=manifest['kernel_ref'],result_sha256=sha(files['result.json']),
                per_source_sha256=sha(files['per_source.jsonl']),stems_file=row['stems_file'],
                stems_sha256=row['stems_sha256'],settings=row['settings'],checkpoints=row['checkpoints'])
    cohorts={}
    for name,ids in expected.items():
        found=ids&labels.keys()
        cohorts[name]=dict(n_expected=len(ids),n_classified=len(found),complete=found==ids,
            missing_sources=sorted(ids-found),sources={sid:labels[sid] for sid in sorted(found)})
    output=dict(schema='sc203-v25-W5-domains-v1',utc=datetime.now(timezone.utc).isoformat(),
        status='COMPLETE_DOMAIN_METADATA' if len(labels)==154 else 'PARTIAL_DOMAIN_METADATA',
        cohorts=cohorts,inputs=inputs,threshold_fitting=False,local_scientific_calls=0,
        labels_recomputed=False,adopted_ears_required_before_scoring=True,reserve_accessed=False)
    Path('outputs/v25/provenance/w5_domains.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(dict(status=output['status'],coverage={k:[v['n_classified'],v['n_expected']] for k,v in cohorts.items()},local_scientific_calls=0)))


if __name__=='__main__':main()
