"""Apply the user's residual-mode ruling to existing verified metadata only."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    assert not Path('STOP').exists() and not Path('../../STOP').exists()
    assert shutil.disk_usage('.').free >= 50_000_000_000
    original = Path('outputs/v29/provenance/train_selection_verified.json')
    proof = json.loads(original.read_text())
    source = Path(proof['result_path'])
    assert sha(source) == proof['result_sha256']
    old = json.loads(source.read_text())
    assert old['test_launch_allowed'] is False
    assert old['selected_models'] == ['melband_kj']
    assert old['same_hardware'] is True
    rows = []
    for pin, candidate in zip(proof['screens'], old['candidates']):
        p = Path(pin['result_path'])
        assert sha(p) == pin['result_sha256'] == candidate['result_sha256']
        result = json.loads(p.read_text())
        assert result['source_ids'] == old['source_ids']
        assert result['prereg_sha256'] == proof['prereg_sha256']
        assert result['screen'] == candidate['screen']
        gates = result['screen']['gates']
        assert all(value is True for key, value in gates.items() if key != 'native_resum')
        assert result['screen']['failed_gates'] == ([] if result['separator'] == 'melband_kj' else ['native_resum'])
        rows.append(dict(separator=result['separator'],
            label={'htdemucs':'HTDemucs-residual','scnet_small':'SCNet-residual','melband_kj':'Mel-residual'}[result['separator']],
            screen_result_path=str(p), screen_result_sha256=sha(p),
            native_screen=result['screen'], residual_screen='PASS',
            native_resum_status='NOT_APPLICABLE_IDENTITY',
            accompaniment='mixture_minus_unchanged_native_vocal',
            calibration_f_s=result['screen']['statistics']['consistency_p95'],
            settings=candidate['settings'], source_hashes=candidate['source_hashes']))
    cohort = Path('outputs/v29/cohorts/test60.json')
    assert sha(cohort) == proof['test_cohort_sha256']
    receipt = dict(utc=datetime.now(timezone.utc).isoformat(),
        status='PASS_V29B_RESIDUAL_SELECTION_RULING',
        basis='user reviewer ruling v29a/v29b, before test; metadata adoption, no screen rerun',
        native_selection_path=str(source), native_selection_sha256=sha(source),
        native_verification_path=str(original), native_verification_sha256=sha(original),
        original_prereg_sha256=proof['prereg_sha256'],
        prereg_sha256=sha('docs/v29/PREREG_LOCALISATION.md'),
        request_sha256=sha('docs/v29/REQUEST_v29b.md'),
        decision_path='docs/v28/DECISIONS.md',
        selected_models=[r['separator'] for r in rows], candidates=rows,
        calibration={r['separator']:r['calibration_f_s'] for r in rows},
        test_cohort_sha256=sha(cohort),
        train_cohort_sha256=proof['cohort_sha256'],
        test_launch_allowed=True, model_calls=0, metric_calls=0, bootstrap_calls=0,
        statistics_recomputed=False, native_failures_preserved=True,
        floor_definition='max(f_s, cross-separator vocal distance on C); resum identity not accuracy',
        source_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip())
    out=Path('outputs/v29/provenance/train_selection_residual_v29b.json')
    with out.open('x') as stream: stream.write(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({'receipt':str(out),'models':receipt['selected_models'],'local_numerical_compute':False}))


if __name__ == '__main__':
    main()
