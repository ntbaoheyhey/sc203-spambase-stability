"""Lock W5 metadata eligibility without touching audio, scores, or reserved outcomes."""
from collections import Counter
from datetime import datetime,timezone
import hashlib,json
from pathlib import Path


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    paths=dict(phase_r='outputs/v16_20261108T162135Z/v21/phase-r-extension-v1/combined-manifest.json',
        fgd_dev='outputs/v16_20261108T162135Z/v21/fgd-data-v2/fgd-dev.json',
        vocal_calibration='outputs/v25/cohorts/t5_train40.json',
        novocal_calibration='outputs/v25/cohorts/t5_no_vocal40.json',
        method_split='outputs/v25/cohorts/method_split_v25i.json')
    data={k:json.loads(Path(p).read_text()) for k,p in paths.items()}
    calibration={r['source_id'] for k in ['vocal_calibration','novocal_calibration'] for r in data[k]['items']}
    reserve={r['source_id'] for r in data['method_split']['reserve']}
    assert len(calibration)==80 and len(reserve)==10
    cohorts={}
    for name,n in [('phase_r',100),('fgd_dev',64)]:
        meta=data[name];rows=meta['rows'];source_ids={r['source_id'] for r in rows}
        assert meta['dataset_revision']=='04cc0dd51ff748b41373308d9ee152796c840233'
        assert len(source_ids)==n and len(rows)==7*n and len({r['id'] for r in rows})==len(rows)
        assert set(Counter(r['source_id'] for r in rows).values())=={7}
        assert all(r['official_split']=='train' for r in rows)
        assert not source_ids&calibration
        eligible=[r for r in rows if r['source_id'] not in reserve]
        cohorts[name]=dict(original_sources=n,original_variants=len(rows),
            calibration_overlap=[],protected_reserve_sources=sorted(source_ids&reserve),
            eligible_sources=sorted({r['source_id'] for r in eligible}),eligible_variants=len(eligible),
            metadata=eligible,asset_bindings_verified=False,
            status='WAIT_ADOPTED_PAIRS_AND_ASSET_BINDINGS',threshold_fitting=False)
    assert len(cohorts['phase_r']['eligible_sources'])==100
    assert len(cohorts['fgd_dev']['eligible_sources'])==54
    assert not set(cohorts['phase_r']['eligible_sources'])&set(cohorts['fgd_dev']['eligible_sources'])
    record=dict(schema='sc203-v25-W5-metadata-inventory-v1',utc=datetime.now(timezone.utc).isoformat(),
        inputs=[dict(role=k,ref=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest()) for k,p in paths.items()],
        cohorts=cohorts,calibration_sources=sorted(calibration),protected_reserve_sources=sorted(reserve),
        source_disjoint=True,audio_accessed=False,quality_numbers_read=0,metric_calls=0,
        decision='Phase R100 first; fgd-dev54 only while ten reserve sources stay closed; never claim full64',
        required_gates=['adopted independent ear pair by domain','immutable TRAIN thresholds and measurement hashes',
            'verified owner-local C/X/V/Cv/S files','prospective binding fixtures on Kaggle before scoring'])
    path=Path('outputs/v25/cohorts/w5_inventory.json');assert not path.exists()
    path.write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:{f:v[f] for f in ['original_sources','eligible_variants','status']} for k,v in cohorts.items()}))


if __name__=='__main__':main()
